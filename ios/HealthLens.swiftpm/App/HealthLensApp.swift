import SwiftUI

@main
struct HealthLensApp: App {
    @StateObject private var appSettings = AppSettings.shared
    
    var body: some Scene {
        WindowGroup {
            ContentView()
                .preferredColorScheme(appSettings.colorScheme)
        }
    }
}
