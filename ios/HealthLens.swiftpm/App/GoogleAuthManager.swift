import SwiftUI
import AuthenticationServices

/// Manages Google Sign-In using ASWebAuthenticationSession (web-based OAuth flow)
/// This approach works in Swift Playgrounds without requiring external SDK dependencies
class GoogleAuthManager: NSObject, ObservableObject, ASWebAuthenticationPresentationContextProviding {
    static let shared = GoogleAuthManager()
    
    @Published var isAuthenticating = false
    @Published var error: String?
    
    // MARK: - Configuration
    // Replace these with your actual Google OAuth credentials from Google Cloud Console
    // https://console.cloud.google.com/apis/credentials
    
    // Your Google OAuth Client ID (for iOS)
    private let clientId = "922529472148-ktv52fpika3srlornfctib7hhivth8o2.apps.googleusercontent.com"
    
    // Your app's bundle identifier (used for redirect)
    private let bundleId = "com.healthlens.app"
    
    // Scopes we're requesting from Google
    private let scopes = ["openid", "email", "profile"]
    
    // MARK: - Public API
    
    /// Start the Google Sign-In flow
    /// - Parameter completion: Called with either (idToken, accessToken) on success or nil on failure
    func signIn(completion: @escaping (String?, String?) -> Void) {
        isAuthenticating = true
        error = nil
        
        // Build the Google OAuth URL
        guard let authURL = buildAuthURL() else {
            error = "Failed to build authentication URL"
            isAuthenticating = false
            completion(nil, nil)
            return
        }
        
        // The redirect scheme is typically your reversed client ID
        let callbackScheme = getCallbackScheme()
        
        // Create the authentication session
        let session = ASWebAuthenticationSession(
            url: authURL,
            callbackURLScheme: callbackScheme
        ) { [weak self] callbackURL, authError in
            DispatchQueue.main.async {
                self?.isAuthenticating = false
                
                if let authError = authError {
                    // User cancelled or error occurred
                    if (authError as NSError).code == ASWebAuthenticationSessionError.canceledLogin.rawValue {
                        self?.error = "Sign-in cancelled"
                    } else {
                        self?.error = authError.localizedDescription
                    }
                    completion(nil, nil)
                    return
                }
                
                guard let callbackURL = callbackURL else {
                    self?.error = "No callback URL received"
                    completion(nil, nil)
                    return
                }
                
                // Parse the authorization code from the callback
                self?.handleCallback(url: callbackURL, completion: completion)
            }
        }
        
        session.presentationContextProvider = self
        session.prefersEphemeralWebBrowserSession = false
        
        if !session.start() {
            isAuthenticating = false
            error = "Failed to start authentication session"
            completion(nil, nil)
        }
    }
    
    // MARK: - ASWebAuthenticationPresentationContextProviding
    
    func presentationAnchor(for session: ASWebAuthenticationSession) -> ASPresentationAnchor {
        // Return the key window for presentation
        guard let scene = UIApplication.shared.connectedScenes.first as? UIWindowScene,
              let window = scene.windows.first else {
            return UIWindow()
        }
        return window
    }
    
    // MARK: - Private Methods
    
    private func buildAuthURL() -> URL? {
        var components = URLComponents(string: "https://accounts.google.com/o/oauth2/v2/auth")
        
        let scopeString = scopes.joined(separator: " ")
        let redirectURI = "\(getCallbackScheme()):/oauth2callback"
        
        components?.queryItems = [
            URLQueryItem(name: "client_id", value: clientId),
            URLQueryItem(name: "redirect_uri", value: redirectURI),
            URLQueryItem(name: "response_type", value: "code"),
            URLQueryItem(name: "scope", value: scopeString),
            URLQueryItem(name: "access_type", value: "offline"),
            URLQueryItem(name: "prompt", value: "select_account")
        ]
        
        return components?.url
    }
    
    private func getCallbackScheme() -> String {
        // The callback scheme is typically your reversed client ID
        // For example: com.googleusercontent.apps.123456789-abcdef
        let parts = clientId.components(separatedBy: ".")
        if parts.count >= 4 {
            return "com.googleusercontent.apps.\(parts[0])"
        }
        // Fallback to bundle ID based scheme
        return bundleId
    }
    
    private func handleCallback(url: URL, completion: @escaping (String?, String?) -> Void) {
        // Parse the authorization code from the callback URL
        guard let components = URLComponents(url: url, resolvingAgainstBaseURL: false),
              let queryItems = components.queryItems else {
            error = "Invalid callback URL"
            completion(nil, nil)
            return
        }
        
        // Check for errors in the callback
        if let errorParam = queryItems.first(where: { $0.name == "error" })?.value {
            error = "OAuth error: \(errorParam)"
            completion(nil, nil)
            return
        }
        
        // Get the authorization code
        guard let code = queryItems.first(where: { $0.name == "code" })?.value else {
            error = "No authorization code received"
            completion(nil, nil)
            return
        }
        
        // Exchange the code for tokens via your backend
        let redirectURI = "\(getCallbackScheme()):/oauth2callback"
        exchangeCodeForTokens(code: code, redirectURI: redirectURI, completion: completion)
    }
    
    private func exchangeCodeForTokens(code: String, redirectURI: String, completion: @escaping (String?, String?) -> Void) {
        // Send the authorization code to your backend, which will exchange it for tokens
        // This is more secure than doing the token exchange on the client
        
        Task {
            do {
                let (token, _) = try await APIService.shared.exchangeGoogleCode(code: code, redirectURI: redirectURI)
                await MainActor.run {
                    // Return the token - the caller will handle login
                    completion(token, nil)
                }
            } catch {
                await MainActor.run {
                    self.error = error.localizedDescription
                    completion(nil, nil)
                }
            }
        }
    }
}

// MARK: - SwiftUI View Extension for Easy Usage

extension View {
    /// Add this modifier to enable Google Sign-In handling
    func googleSignInHandler() -> some View {
        self.onOpenURL { url in
            // Handle any deep links if needed
            print("Received URL: \(url)")
        }
    }
}
