import SwiftUI

struct TermsAcceptanceView: View {
    @Binding var isPresented: Bool
    
    var body: some View {
        ZStack {
            Color(UIColor.systemBackground).ignoresSafeArea()
            
            VStack(spacing: 20) {
                Spacer()
                
                Image(systemName: "hand.raised.fill")
                    .font(.system(size: 60))
                    .foregroundColor(.purple)
                    .padding()
                    .background(Color.purple.opacity(0.1))
                    .clipShape(Circle())
                
                VStack(spacing: 12) {
                    Text("Welcome to Health Lens")
                        .font(.largeTitle)
                        .fontWeight(.bold)
                        .multilineTextAlignment(.center)
                        .layoutPriority(1)
                    
                    Text("Before you start, please review our terms.")
                        .font(.body)
                        .foregroundColor(.secondary)
                        .multilineTextAlignment(.center)
                }
                
                ScrollView {
                    VStack(alignment: .leading, spacing: 20) {
                        DisclaimerRow(icon: "exclamationmark.triangle.fill", color: .red, title: "No Medical Advice", text: "This app is for informational purposes only. AI results can be inaccurate. It is NOT a substitute for professional medical advice.")
                        
                        DisclaimerRow(icon: "eye.trianglebadge.exclamationmark.fill", color: .orange, title: "Verify AI Results", text: "Artificial Intelligence can make mistakes. You MUST verify all medication names, dosages, and instructions with a pharmacist or doctor.")
                        
                        DisclaimerRow(icon: "lock.shield.fill", color: .blue, title: "Data Privacy", text: "Your data is encrypted. We use third-party AI services (Google Gemini) to process images. By using this, you consent to this processing.")
                        
                        DisclaimerRow(icon: "checkmark.seal.fill", color: .green, title: "User Responsibility", text: "You are solely responsible for ensuring the accuracy of your medication tracking.")
                    }
                    .padding()
                    .background(Color(UIColor.secondarySystemBackground))
                    .cornerRadius(20)
                }
                
                Spacer()
                
                Button(action: {
                    HapticManager.shared.success()
                    UserDefaults.standard.set(true, forKey: "hasAcceptedTerms")
                    isPresented = false
                }) {
                    Text("I Agree & Continue")
                        .font(.headline)
                        .foregroundColor(.white)
                        .frame(maxWidth: .infinity)
                        .frame(height: 56)
                        .background(Color.purple)
                        .cornerRadius(16)
                        .shadow(radius: 5)
                }
                .padding(.bottom, 20)
            }
            .padding(24)
        }
    }
}

struct DisclaimerRow: View {
    let icon: String
    let color: Color
    let title: String
    let text: String
    
    var body: some View {
        HStack(alignment: .top, spacing: 15) {
            Image(systemName: icon)
                .foregroundColor(color)
                .font(.title3)
                .frame(width: 24)
            
            VStack(alignment: .leading, spacing: 5) {
                Text(title)
                    .font(.headline)
                Text(text)
                    .font(.subheadline)
                    .foregroundColor(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            }
        }
    }
}
