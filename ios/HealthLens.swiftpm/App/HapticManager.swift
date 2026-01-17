import SwiftUI
import UIKit

/// Centralized haptic feedback manager for the HealthLens app
class HapticManager {
    static let shared = HapticManager()
    
    private let impactLight = UIImpactFeedbackGenerator(style: .light)
    private let impactMedium = UIImpactFeedbackGenerator(style: .medium)
    private let impactHeavy = UIImpactFeedbackGenerator(style: .heavy)
    private let notification = UINotificationFeedbackGenerator()
    private let selectionGenerator = UISelectionFeedbackGenerator()
    
    private init() {
        // Pre-warm the generators for faster response
        impactLight.prepare()
        impactMedium.prepare()
        notification.prepare()
        selectionGenerator.prepare()
    }
    
    /// Light tap for selections and minor interactions
    func selectionFeedback() {
        selectionGenerator.selectionChanged()
    }
    
    /// Success feedback for completed actions (dose taken, saved, etc.)
    func success() {
        notification.notificationOccurred(.success)
    }
    
    /// Warning feedback for important alerts
    func warning() {
        notification.notificationOccurred(.warning)
    }
    
    /// Error feedback for failed actions
    func error() {
        notification.notificationOccurred(.error)
    }
    
    /// Light impact for button taps
    func lightImpact() {
        impactLight.impactOccurred()
    }
    
    /// Medium impact for confirmations
    func mediumImpact() {
        impactMedium.impactOccurred()
    }
    
    /// Heavy impact for significant actions
    func heavyImpact() {
        impactHeavy.impactOccurred()
    }
}

// MARK: - Toast View for brief feedback messages

struct ToastView: View {
    let message: String
    let icon: String
    let color: Color
    
    var body: some View {
        HStack(spacing: 10) {
            Image(systemName: icon)
                .font(.headline)
            Text(message)
                .font(.subheadline)
                .fontWeight(.medium)
        }
        .foregroundColor(.white)
        .padding(.horizontal, 20)
        .padding(.vertical, 12)
        .background(color)
        .cornerRadius(25)
        .shadow(color: color.opacity(0.3), radius: 10, x: 0, y: 5)
    }
}

// MARK: - Toast Modifier

struct ToastModifier: ViewModifier {
    @Binding var isShowing: Bool
    let message: String
    let icon: String
    let color: Color
    let duration: Double
    
    func body(content: Content) -> some View {
        ZStack {
            content
            
            if isShowing {
                VStack {
                    Spacer()
                    ToastView(message: message, icon: icon, color: color)
                        .transition(.move(edge: .bottom).combined(with: .opacity))
                        .padding(.bottom, 100)
                }
                .animation(.spring(), value: isShowing)
                .onAppear {
                    DispatchQueue.main.asyncAfter(deadline: .now() + duration) {
                        withAnimation {
                            isShowing = false
                        }
                    }
                }
            }
        }
    }
}

extension View {
    func toast(isShowing: Binding<Bool>, message: String, icon: String = "checkmark.circle.fill", color: Color = .green, duration: Double = 2.0) -> some View {
        modifier(ToastModifier(isShowing: isShowing, message: message, icon: icon, color: color, duration: duration))
    }
}
