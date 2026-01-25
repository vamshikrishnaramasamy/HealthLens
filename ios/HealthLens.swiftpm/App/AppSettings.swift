import SwiftUI

class AppSettings: ObservableObject {
    static let shared = AppSettings()
    
    // ============================================
    // API CONFIGURATION
    // ============================================
    // Set to true when deploying to production
    static let isProduction = true
    
    // Production URL (Oracle Cloud VPS)
    static let productionURL = "https://healthlens.duckdns.org"
    
    // Local development URL (your Mac's IP)
    static let localURL = "http://192.168.1.65:5001"
    
    // The active API base URL
    static var apiBaseURL: String {
        return isProduction ? productionURL : localURL
    }
    
    // ============================================
    // APP SETTINGS
    // ============================================
    @AppStorage("darkMode") var isDarkMode: Bool = false {
        didSet {
            objectWillChange.send()
        }
    }
    
    var colorScheme: ColorScheme? {
        isDarkMode ? .dark : .light
    }
}
