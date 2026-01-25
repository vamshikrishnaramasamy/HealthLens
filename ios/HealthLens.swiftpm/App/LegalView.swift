import SwiftUI

struct LegalView: View {
    var body: some View {
        List {
            Section(header: Text("Medical Disclaimer")) {
                VStack(alignment: .leading, spacing: 10) {
                    HStack {
                        Image(systemName: "exclamationmark.triangle.fill")
                            .foregroundColor(.red)
                        Text("Important Notice")
                            .font(.headline)
                            .foregroundColor(.red)
                    }
                    
                    Text("Health Lens is an AI-powered tool provided for informational purposes only. It is NOT a substitute for professional medical advice, diagnosis, or treatment.")
                        .font(.subheadline)
                        .fixedSize(horizontal: false, vertical: true)
                    
                    Text("Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition.")
                        .font(.subheadline)
                        .fixedSize(horizontal: false, vertical: true)
                    
                    Text("Never disregard professional medical advice or delay in seeking it because of something you have read on this application.")
                        .font(.caption)
                        .foregroundColor(.secondary)
                        .fixedSize(horizontal: false, vertical: true)
                }
                .padding(.vertical, 8)
            }
            
            Section(header: Text("Legal Documents")) {
                NavigationLink(destination: ScrollView { Text(termsText).padding() }.navigationTitle("Terms of Service")) {
                    Label("Terms of Service", systemImage: "doc.text")
                }
                
                NavigationLink(destination: ScrollView { Text(privacyText).padding() }.navigationTitle("Privacy Policy")) {
                    Label("Privacy Policy", systemImage: "hand.raised.fill")
                }
            }
            
            Section(header: Text("About AI Accuracy")) {
                VStack(alignment: .leading, spacing: 5) {
                    Text("AI-Generated Content")
                        .font(.headline)
                    Text("This app uses Google's Gemini AI to analyze images. AI-generated results can be inaccurate or misleading. Verify all medication details before consumption.")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
                .padding(.vertical, 5)
            }
            
            Section(footer: Text("© 2026 Health Lens. All rights reserved.")) {
                EmptyView()
            }
        }
        .navigationTitle("Legal & Disclaimers")
        .listStyle(InsetGroupedListStyle())
    }
    
    var termsText: String {
        """
        TERMS OF SERVICE
        
        Last Updated: January 2026
        
        1. ACCEPTANCE OF TERMS
        By accessing and using the Health Lens application, you accept and agree to be bound by the terms and provision of this agreement.
        
        2. NO MEDICAL ADVICE
        This app provides medication tracking and identification assistance. IT DOES NOT PROVIDE MEDICAL ADVICE. All content is for informational purposes only.
        
        3. USER RESPONSIBILITY
        You are solely responsible for verifying the accuracy of any data entered into or retrieved by the App. You acknowledge that AI scanning features may produce errors.
        
        4. LIMITATION OF LIABILITY
        In no event shall Health Lens, its directors, employees, partners, agents, suppliers, or affiliates, be liable for any indirect, incidental, special, consequential or punitive damages, including without limitation, loss of profits, data, use, goodwill, or other intangible losses, resulting from your access to or use of the Service.
        
        5. CHANGES
        We reserve the right, at our sole discretion, to modify or replace these Terms at any time.
        """
    }
    
    var privacyText: String {
        """
        PRIVACY POLICY
        
        Last Updated: January 2026
        
        1. INFORMATION COLLECTION
        We collect information you provide directly to us, such as when you create an account, add medications, or take photos.
        
        2. USE OF INFORMATION
        We use the information we collect to operate and improve our services, including analyzing pill images using third-party AI services (Google Gemini).
        
        3. DATA SECURITY
        We implement reasonable security measures to protect your personal information. However, no method of transmission over the Internet is 100% secure.
        
        4. THIRD-PARTY SERVICES
        We use Google Cloud and other third-party services to interpret data. Be aware that images uploaded for analysis are processed by these providers.
        """
    }
}
