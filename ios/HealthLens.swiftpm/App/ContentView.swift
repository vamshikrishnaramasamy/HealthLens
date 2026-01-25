import SwiftUI

struct ContentView: View {
    @ObservedObject var session = SessionManager.shared
    @State private var isOnboarding = false // Set to false if you want to skip onboarding for now
    @State private var showTerms = !UserDefaults.standard.bool(forKey: "hasAcceptedTerms")
    
    var body: some View {
        Group {
            if !session.isAuthenticated {
                LoginView()
            } else if isOnboarding {
                OnboardingView(isOnboarding: $isOnboarding)
            } else {
                MainTabView()
            }
        }
        .fullScreenCover(isPresented: $showTerms) {
            TermsAcceptanceView(isPresented: $showTerms)
        }
    }
}

struct OnboardingView: View {
    @Binding var isOnboarding: Bool
    
    var body: some View {
        VStack(spacing: 30) {
            Spacer()
            
            ZStack {
                Circle()
                    .fill(Color.purple.opacity(0.1))
                    .frame(width: 150, height: 150)
                
                Image(systemName: "heart.text.square.fill")
                    .resizable()
                    .scaledToFit()
                    .frame(width: 80, height: 80)
                    .foregroundColor(.purple)
            }
            
            VStack(spacing: 10) {
                Text("Health Lens")
                    .font(.system(size: 42, weight: .bold, design: .rounded))
                
                Text("AI-Powered Medication Management")
                    .font(.headline)
                    .foregroundColor(.secondary)
                    .multilineTextAlignment(.center)
            }
            
            VStack(alignment: .leading, spacing: 20) {
                FeatureRow(icon: "bolt.fill", title: "Smart Scanning", description: "Instantly identify pills using Gemini AI")
                FeatureRow(icon: "bell.fill", title: "Timely Reminders", description: "Never miss a dose with smart notifications")
                FeatureRow(icon: "person.2.fill", title: "Family Care", description: "Manage medications for your loved ones")
            }
            .padding(.horizontal, 40)
            
            Spacer()
            
            Button(action: {
                withAnimation {
                    isOnboarding = false
                }
            }) {
                Text("Get Started")
                    .font(.headline)
                    .foregroundColor(.white)
                    .frame(maxWidth: .infinity)
                    .frame(height: 56)
                    .background(Color.purple)
                    .cornerRadius(16)
                    .padding(.horizontal, 30)
                    .shadow(color: Color.purple.opacity(0.3), radius: 10, x: 0, y: 5)
            }
            .padding(.bottom, 30)
        }
    }
}

struct FeatureRow: View {
    let icon: String
    let title: String
    let description: String
    
    var body: some View {
        HStack(spacing: 15) {
            Image(systemName: icon)
                .foregroundColor(.purple)
                .font(.title3)
                .frame(width: 30)
            
            VStack(alignment: .leading) {
                Text(title)
                    .font(.subheadline)
                    .fontWeight(.bold)
                Text(description)
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
        }
    }
}

struct MainTabView: View {
    var body: some View {
        TabView {
            DashboardView()
                .tabItem {
                    Label("Home", systemImage: "house.fill")
                }
            
            ScannerView()
                .tabItem {
                    Label("Scan", systemImage: "camera.fill")
                }
            
            NutritionView()
                .tabItem {
                    Label("Nutrition", systemImage: "leaf.fill")
                }
            
            FamilyView()
                .tabItem {
                    Label("Family", systemImage: "person.2.fill")
                }
            
            ProfileView()
                .tabItem {
                    Label("Profile", systemImage: "person.crop.circle.fill")
                }
        }
        .accentColor(.purple)
    }
}

struct ContentView_Previews: PreviewProvider {
    static var previews: some View {
        ContentView()
    }
}
