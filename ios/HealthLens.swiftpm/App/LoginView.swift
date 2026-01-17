import SwiftUI

enum LoginField: Hashable {
    case email, password
}

struct LoginView: View {
    @State private var email = ""
    @State private var password = ""
    @State private var isLoading = false
    @State private var errorMessage: String? = nil
    @FocusState private var focusedField: LoginField?
    
    var body: some View {
        NavigationView {
            VStack(spacing: 25) {
                VStack(spacing: 15) {
                    Image(systemName: "heart.text.square.fill")
                        .resizable()
                        .scaledToFit()
                        .frame(width: 80, height: 80)
                        .foregroundColor(.purple)
                    
                    Text("Welcome Back")
                        .font(.largeTitle)
                        .fontWeight(.bold)
                }
                .padding(.top, 40)
                
                VStack(spacing: 20) {
                    CustomTextField(icon: "envelope.fill", placeholder: "Email", text: $email)
                        .keyboardType(.emailAddress)
                        .autocapitalization(.none)
                        .focused($focusedField, equals: .email)
                        .submitLabel(.next)
                        .onSubmit { focusedField = .password }
                    
                    CustomSecureField(icon: "lock.fill", placeholder: "Password", text: $password)
                        .focused($focusedField, equals: .password)
                        .submitLabel(.go)
                        .onSubmit { if !email.isEmpty && !password.isEmpty { login() } }
                }
                .padding(.horizontal, 30)
                
                if let error = errorMessage {
                    Text(error)
                        .foregroundColor(.red)
                        .font(.caption)
                        .padding(.horizontal)
                }
                
                Button(action: {
                    HapticManager.shared.lightImpact()
                    login()
                }) {
                    if isLoading {
                        ProgressView()
                            .progressViewStyle(CircularProgressViewStyle(tint: .white))
                    } else {
                        Text("Login")
                            .font(.headline)
                            .foregroundColor(.white)
                    }
                }
                .frame(maxWidth: .infinity)
                .frame(height: 56)
                .background(Color.purple)
                .cornerRadius(16)
                .padding(.horizontal, 30)
                .disabled(isLoading || email.isEmpty || password.isEmpty)
                
                // Or divider
                HStack {
                    Rectangle()
                        .fill(Color.gray.opacity(0.3))
                        .frame(height: 1)
                    Text("or")
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                    Rectangle()
                        .fill(Color.gray.opacity(0.3))
                        .frame(height: 1)
                }
                .padding(.horizontal, 30)
                
                // Google Sign In
                GoogleSignInButton(isLoading: $isLoading) {
                    signInWithGoogle()
                }
                .padding(.horizontal, 30)
                
                Spacer()
                
                HStack {
                    Text("Don't have an account?")
                        .foregroundColor(.secondary)
                    NavigationLink(destination: SignupView()) {
                        Text("Sign Up")
                            .foregroundColor(.purple)
                            .fontWeight(.bold)
                    }
                }
                .padding(.bottom, 10)
                
                Button("🚀 Auto-Login (Test)") {
                    email = "test@example.com"
                    password = "password123"
                    login()
                }
                .font(.caption)
                .padding(8)
                .background(Color.green.opacity(0.1))
                .cornerRadius(8)
                .padding(.bottom, 20)
            }
            .background(Color(UIColor.systemBackground).edgesIgnoringSafeArea(.all))
            .navigationBarHidden(true)
            .onTapGesture { focusedField = nil }
        }
        .background(Color(UIColor.systemBackground).edgesIgnoringSafeArea(.all))
    }
    
    func login() {
        isLoading = true
        errorMessage = nil
        
        Task {
            do {
                let (token, user) = try await APIService.shared.login(email: email, password: Array(password))
                await MainActor.run {
                    SessionManager.shared.login(token: token, user: user)
                    isLoading = false
                }
            } catch {
                await MainActor.run {
                    errorMessage = error.localizedDescription
                    isLoading = false
                }
            }
        }
    }
    
    func signInWithGoogle() {
        isLoading = true
        errorMessage = nil
        HapticManager.shared.lightImpact()
        
        // Check if real OAuth credentials are configured
        let useRealOAuth = true // Real OAuth credentials are now configured
        
        if useRealOAuth {
            // Use real Google OAuth flow via ASWebAuthenticationSession
            GoogleAuthManager.shared.signIn { [self] token, _ in
                if let token = token {
                    // Token exchange was successful
                    // Set the token on APIService so the subsequent request can use it
                    APIService.shared.token = token
                    
                    // Login the user by fetching their profile
                    Task {
                        do {
                            let profile = try await APIService.shared.fetchProfile()
                            await MainActor.run {
                                HapticManager.shared.success()
                                SessionManager.shared.login(token: token, user: profile)
                                isLoading = false
                            }
                        } catch {
                            await MainActor.run {
                                HapticManager.shared.error()
                                errorMessage = error.localizedDescription
                                isLoading = false
                            }
                        }
                    }
                } else {
                    isLoading = false
                    errorMessage = GoogleAuthManager.shared.error ?? "Google Sign-In failed"
                    HapticManager.shared.error()
                }
            }
        }
    }
}

struct CustomTextField: View {
    let icon: String
    let placeholder: String
    @Binding var text: String
    
    var body: some View {
        HStack {
            Image(systemName: icon)
                .foregroundColor(.purple.opacity(0.7))
                .frame(width: 25)
            TextField(placeholder, text: $text)
        }
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(12)
        .shadow(color: Color.black.opacity(0.05), radius: 5, x: 0, y: 2)
    }
}

struct CustomSecureField: View {
    let icon: String
    let placeholder: String
    @Binding var text: String
    
    var body: some View {
        HStack {
            Image(systemName: icon)
                .foregroundColor(.purple.opacity(0.7))
                .frame(width: 25)
            SecureField(placeholder, text: $text)
        }
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(12)
        .shadow(color: Color.black.opacity(0.05), radius: 5, x: 0, y: 2)
    }
}


