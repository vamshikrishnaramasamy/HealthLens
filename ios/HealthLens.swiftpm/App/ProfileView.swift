import SwiftUI

struct ProfileView: View {
    @State private var notificationsEnabled = true
    @State private var showCopiedToast = false
    @ObservedObject var appSettings = AppSettings.shared
    @ObservedObject var session = SessionManager.shared
    
    var body: some View {
        NavigationView {
            List {
                Section {
                    HStack(spacing: 15) {
                        ZStack {
                            Circle()
                                .fill(Color.purple.opacity(0.1))
                                .frame(width: 60, height: 60)
                            Text(String(session.currentUser?.name.first ?? "U"))
                                .font(.title3)
                                .fontWeight(.bold)
                                .foregroundColor(.purple)
                        }
                        
                        VStack(alignment: .leading, spacing: 4) {
                            Text(session.currentUser?.name ?? "User")
                                .font(.headline)
                            Text(session.currentUser?.email ?? "email@example.com")
                                .font(.subheadline)
                                .foregroundColor(.secondary)
                        }
                    }
                    .padding(.vertical, 8)
                }
                
                Section(header: Text("Health Settings")) {
                    NavigationLink(destination: EmergencyContactsView()) {
                        Label("Emergency Contacts", systemImage: "phone.circle.fill")
                    }
                    NavigationLink(destination: MedicalHistoryView()) {
                        Label("Medical History", systemImage: "heart.text.square.fill")
                    }
                    NavigationLink(destination: PharmacyInsuranceView()) {
                        Label("Pharmacy & Insurance", systemImage: "cross.case.fill")
                    }
                }
                
                Section(header: Text("Family Sharing"), footer: Text("Give this code to family members so they can monitor your adherence. Tap the code to copy.")) {
                    HStack {
                        Label("Access Code", systemImage: "key.fill")
                        Spacer()
                        if let code = session.currentUser?.access_code {
                            Button(action: {
                                UIPasteboard.general.string = code
                                HapticManager.shared.success()
                                withAnimation {
                                    showCopiedToast = true
                                }
                            }) {
                                HStack(spacing: 6) {
                                    Text(code)
                                        .font(.system(.headline, design: .monospaced))
                                        .fontWeight(.bold)
                                    Image(systemName: "doc.on.doc")
                                        .font(.caption)
                                }
                                .foregroundColor(.purple)
                            }
                        } else {
                            Text("Not Generated")
                                .foregroundColor(.secondary)
                        }
                    }
                    
                    Button(action: {
                        HapticManager.shared.lightImpact()
                        generateCode()
                    }) {
                        Text(session.currentUser?.access_code == nil ? "Generate Code" : "Refresh Code")
                            .foregroundColor(.purple)
                    }
                }
                
                Section(header: Text("App Settings")) {
                    Toggle(isOn: $notificationsEnabled) {
                        Label("Reminders", systemImage: "bell.fill")
                    }
                    Toggle(isOn: $appSettings.isDarkMode) {
                        Label("Dark Mode", systemImage: "moon.fill")
                    }
                    NavigationLink(destination: LegalView()) {
                        Label("Legal & Disclaimers", systemImage: "exclamationmark.shield.fill")
                    }
                }
                
                Section(header: Text("Account")) {
                    Button(action: {
                        session.logout()
                    }) {
                        Text("Sign Out")
                            .foregroundColor(.red)
                    }
                }
            }
            .navigationTitle("Profile")
            .toast(isShowing: $showCopiedToast, message: "Copied to clipboard!", icon: "doc.on.doc.fill", color: .purple, duration: 1.5)
        }
    }
    
    func generateCode() {
        Task {
            do {
                let code = try await APIService.shared.generateAccessCode()
                await MainActor.run {
                    var updatedUser = session.currentUser
                    updatedUser?.access_code = code
                    session.currentUser = updatedUser
                }
            } catch {
                print("Error generating code: \(error)")
            }
        }
    }
}
