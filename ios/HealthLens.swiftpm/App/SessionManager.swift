import Foundation
import SwiftUI

class SessionManager: ObservableObject {
    @Published var isAuthenticated = false
    @Published var currentUser: UserProfile? = nil
    
    static let shared = SessionManager()
    
    private let tokenKey = "healthlens_auth_token"
    
    init() {
        checkSession()
    }
    
    func checkSession() {
        if let token = UserDefaults.standard.string(forKey: tokenKey) {
            APIService.shared.token = token
            self.isAuthenticated = true
            // Fetch user profile in background
            Task {
                do {
                    let profile = try await APIService.shared.fetchProfile()
                    await MainActor.run {
                        self.currentUser = profile
                    }
                } catch {
                    print("Failed to fetch profile on session restore: \(error)")
                    // Token might be invalid, log out
                    await MainActor.run {
                        self.logout()
                    }
                }
            }
        }
    }
    
    func login(token: String, user: UserProfile) {
        UserDefaults.standard.set(token, forKey: tokenKey)
        APIService.shared.token = token
        self.currentUser = user
        self.isAuthenticated = true
    }
    
    func logout() {
        UserDefaults.standard.removeObject(forKey: tokenKey)
        APIService.shared.token = nil
        self.currentUser = nil
        self.isAuthenticated = false
    }
}
