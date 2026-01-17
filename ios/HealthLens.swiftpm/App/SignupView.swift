import SwiftUI

enum SignupField: Hashable {
    case name, email, password
}

struct SignupView: View {
    @State private var name = ""
    @State private var email = ""
    @State private var password = ""
    @State private var isLoading = false
    @State private var errorMessage: String? = nil
    @Environment(\.dismiss) var dismiss
    @FocusState private var focusedField: SignupField?
    
    var body: some View {
        ScrollView {
            VStack(spacing: 25) {
                VStack(spacing: 15) {
                    Image(systemName: "person.badge.plus.fill")
                        .resizable()
                        .scaledToFit()
                        .frame(width: 80, height: 80)
                        .foregroundColor(.purple)
                    
                    Text("Create Account")
                        .font(.largeTitle)
                        .fontWeight(.bold)
                    
                    Text("Join Health Lens today")
                        .foregroundColor(.secondary)
                }
                .padding(.top, 40)
                
                VStack(spacing: 20) {
                    CustomTextField(icon: "person.fill", placeholder: "Full Name", text: $name)
                        .autocapitalization(.words)
                        .focused($focusedField, equals: .name)
                        .submitLabel(.next)
                        .onSubmit { focusedField = .email }
                    
                    CustomTextField(icon: "envelope.fill", placeholder: "Email", text: $email)
                        .keyboardType(.emailAddress)
                        .autocapitalization(.none)
                        .focused($focusedField, equals: .email)
                        .submitLabel(.next)
                        .onSubmit { focusedField = .password }
                    
                    CustomSecureField(icon: "lock.fill", placeholder: "Password", text: $password)
                        .focused($focusedField, equals: .password)
                        .submitLabel(.go)
                        .onSubmit { if !name.isEmpty && !email.isEmpty && !password.isEmpty { register() } }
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
                    register()
                }) {
                    if isLoading {
                        ProgressView()
                            .progressViewStyle(CircularProgressViewStyle(tint: .white))
                    } else {
                        Text("Create Account")
                            .font(.headline)
                            .foregroundColor(.white)
                    }
                }
                .frame(maxWidth: .infinity)
                .frame(height: 56)
                .background(Color.purple)
                .cornerRadius(16)
                .padding(.horizontal, 30)
                .disabled(isLoading || name.isEmpty || email.isEmpty || password.isEmpty)
                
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
                
                Button("Already have an account? Login") {
                    dismiss()
                }
                .foregroundColor(.purple)
                .padding(.top, 10)
                
                Spacer()
            }
        }
        .background(Color(UIColor.systemBackground).edgesIgnoringSafeArea(.all))
        .navigationBarTitleDisplayMode(.inline)
        .onTapGesture { focusedField = nil }
    }
    
    func register() {
        isLoading = true
        errorMessage = nil
        
        Task {
            do {
                let (token, user) = try await APIService.shared.register(
                    name: name,
                    email: email,
                    password: Array(password)
                )
                await MainActor.run {
                    SessionManager.shared.login(token: token, user: user)
                    isLoading = false
                    // Since it updates SessionManager, ContentView will switch to Dashboard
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
        
        Task {
            do {
                let (token, user) = try await APIService.shared.signInWithGoogle()
                await MainActor.run {
                    HapticManager.shared.success()
                    SessionManager.shared.login(token: token, user: user)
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
    }
}
