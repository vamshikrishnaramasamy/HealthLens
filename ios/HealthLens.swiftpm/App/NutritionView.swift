import SwiftUI
import PhotosUI

struct NutritionView: View {
    @State private var selectedView: NutritionTab = .scan
    
    enum NutritionTab {
        case scan, history
    }
    
    var body: some View {
        NavigationView {
            VStack(spacing: 0) {
                // Header
                VStack(spacing: 8) {
                    Text("Nutrition Tracker")
                        .font(.largeTitle)
                        .fontWeight(.bold)
                        .foregroundColor(.primary)
                    
                    Text("Scan food to get instant nutrition info")
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }
                .padding(.top, 20)
                .padding(.bottom, 10)
                
                // Tab Picker
                Picker("View", selection: $selectedView) {
                    Label("Scan Food", systemImage: "camera.fill")
                        .tag(NutritionTab.scan)
                    Label("History", systemImage: "clock.fill")
                        .tag(NutritionTab.history)
                }
                .pickerStyle(.segmented)
                .padding(.horizontal)
                .padding(.bottom, 20)
                
                // Content
                switch selectedView {
                case .scan:
                    FoodScannerView()
                case .history:
                    NutritionHistoryView()
                }
                
                Spacer()
            }
            .navigationBarHidden(true)
        }
    }
}

// MARK: - Food Scanner View
struct FoodScannerView: View {
    @State private var isScanning = false
    @State private var selectedItem: PhotosPickerItem? = nil
    @State private var selectedImage: UIImage? = nil
    @State private var showCamera = false
    @State private var scanResult: FoodNutrition? = nil
    @State private var showResult = false
    @State private var showAlert = false
    @State private var alertMessage = ""
    
    var body: some View {
        ScrollView {
            VStack(spacing: 25) {
                // Image Preview Area
                if let image = selectedImage {
                    Image(uiImage: image)
                        .resizable()
                        .scaledToFit()
                        .frame(maxHeight: 250)
                        .cornerRadius(16)
                        .shadow(radius: 5)
                        .overlay(
                            Group {
                                if isScanning {
                                    ZStack {
                                        Color.black.opacity(0.5)
                                        VStack(spacing: 15) {
                                            ProgressView()
                                                .scaleEffect(1.5)
                                                .progressViewStyle(CircularProgressViewStyle(tint: .white))
                                            Text("Analyzing with AI...")
                                                .foregroundColor(.white)
                                                .font(.headline)
                                        }
                                    }
                                    .cornerRadius(16)
                                }
                            }
                        )
                        .padding(.horizontal)
                } else {
                    // Placeholder
                    ZStack {
                        RoundedRectangle(cornerRadius: 16)
                            .fill(Color(UIColor.secondarySystemBackground))
                            .frame(height: 200)
                        
                        VStack(spacing: 12) {
                            Image(systemName: "fork.knife.circle.fill")
                                .font(.system(size: 50))
                                .foregroundColor(.green.opacity(0.5))
                            Text("No Image Selected")
                                .foregroundColor(.secondary)
                            Text("Take a photo or select from library")
                                .font(.caption)
                                .foregroundColor(.secondary.opacity(0.7))
                        }
                    }
                    .padding(.horizontal)
                }
                
                // Action Buttons
                VStack(spacing: 12) {
                    HStack(spacing: 12) {
                        // Camera Button
                        Button(action: {
                            HapticManager.shared.lightImpact()
                            showCamera = true
                        }) {
                            Label("Take Photo", systemImage: "camera.fill")
                                .font(.headline)
                                .foregroundColor(.white)
                                .frame(maxWidth: .infinity)
                                .frame(height: 50)
                                .background(Color.green)
                                .cornerRadius(12)
                        }
                        
                        // Library Button
                        PhotosPicker(selection: $selectedItem, matching: .images) {
                            Label("Library", systemImage: "photo.on.rectangle")
                                .font(.headline)
                                .foregroundColor(.green)
                                .frame(maxWidth: .infinity)
                                .frame(height: 50)
                                .background(Color.green.opacity(0.15))
                                .cornerRadius(12)
                        }
                    }
                    
                    // Analyze Button
                    Button(action: {
                        HapticManager.shared.lightImpact()
                        analyzeFood()
                    }) {
                        Label("Analyze Nutrition", systemImage: "sparkles")
                            .font(.headline)
                            .foregroundColor(.white)
                            .frame(maxWidth: .infinity)
                            .frame(height: 55)
                            .background(selectedImage == nil || isScanning ? Color.gray : Color.green)
                            .cornerRadius(12)
                    }
                    .disabled(selectedImage == nil || isScanning)
                }
                .padding(.horizontal)
                
                // Tips
                VStack(alignment: .leading, spacing: 10) {
                    Text("📸 Tips for best results:")
                        .font(.subheadline)
                        .fontWeight(.semibold)
                    
                    VStack(alignment: .leading, spacing: 6) {
                        TipRow(text: "Take photo in good lighting")
                        TipRow(text: "Include the whole meal in frame")
                        TipRow(text: "Avoid blurry images")
                    }
                }
                .padding()
                .background(Color(UIColor.secondarySystemBackground))
                .cornerRadius(12)
                .padding(.horizontal)
            }
            .padding(.vertical)
        }
        .onChange(of: selectedItem) { newItem in
            Task {
                if let data = try? await newItem?.loadTransferable(type: Data.self),
                   let uiImage = UIImage(data: data) {
                    selectedImage = uiImage
                    scanResult = nil
                }
            }
        }
        .alert("Analysis Error", isPresented: $showAlert) {
            Button("OK", role: .cancel) {}
        } message: {
            Text(alertMessage)
        }
        .sheet(isPresented: $showResult) {
            if let result = scanResult {
                NutritionResultView(nutrition: result)
            }
        }
        .fullScreenCover(isPresented: $showCamera) {
            CameraPicker(image: $selectedImage)
                .ignoresSafeArea()
        }
    }
    
    func analyzeFood() {
        guard let image = selectedImage else { return }
        isScanning = true
        
        Task {
            do {
                let result = try await APIService.shared.scanFood(image: image)
                await MainActor.run {
                    HapticManager.shared.success()
                    self.scanResult = result
                    self.isScanning = false
                    self.showResult = true
                }
            } catch {
                await MainActor.run {
                    HapticManager.shared.error()
                    self.isScanning = false
                    self.alertMessage = error.localizedDescription
                    self.showAlert = true
                }
            }
        }
    }
}

struct TipRow: View {
    let text: String
    
    var body: some View {
        HStack(spacing: 8) {
            Image(systemName: "checkmark.circle.fill")
                .foregroundColor(.green)
                .font(.caption)
            Text(text)
                .font(.caption)
                .foregroundColor(.secondary)
        }
    }
}

// MARK: - Nutrition Result View
struct NutritionResultView: View {
    let nutrition: FoodNutrition
    @Environment(\.dismiss) var dismiss
    
    var body: some View {
        ScrollView {
            VStack(spacing: 20) {
                // Drag Indicator
                Capsule()
                    .fill(Color.secondary.opacity(0.3))
                    .frame(width: 40, height: 6)
                    .padding(.top)
                
                // Header
                VStack(spacing: 12) {
                    Image(systemName: "checkmark.circle.fill")
                        .font(.system(size: 60))
                        .foregroundColor(.green)
                    
                    Text(nutrition.food_name)
                        .font(.title)
                        .fontWeight(.bold)
                        .multilineTextAlignment(.center)
                    
                    Text("Serving: \(nutrition.serving_size)")
                        .foregroundColor(.secondary)
                }
                
                // Calories Card
                HStack {
                    VStack(alignment: .leading) {
                        Text("Calories")
                            .font(.headline)
                            .foregroundColor(.secondary)
                        Text("\(nutrition.calories)")
                            .font(.system(size: 48, weight: .bold))
                    }
                    Spacer()
                    
                    // Health Score
                    ZStack {
                        Circle()
                            .stroke(Color.gray.opacity(0.2), lineWidth: 8)
                            .frame(width: 80, height: 80)
                        
                        Circle()
                            .trim(from: 0, to: CGFloat(nutrition.health_score) / 100)
                            .stroke(healthScoreColor, style: StrokeStyle(lineWidth: 8, lineCap: .round))
                            .frame(width: 80, height: 80)
                            .rotationEffect(.degrees(-90))
                        
                        Text("\(nutrition.health_score)")
                            .font(.title2)
                            .fontWeight(.bold)
                    }
                }
                .padding()
                .background(Color(UIColor.secondarySystemBackground))
                .cornerRadius(16)
                .padding(.horizontal)
                
                // Macros
                VStack(alignment: .leading, spacing: 15) {
                    Text("Macronutrients")
                        .font(.headline)
                    
                    MacroRow(label: "Protein", value: nutrition.macros.protein, unit: "g", color: .blue)
                    MacroRow(label: "Carbohydrates", value: nutrition.macros.carbohydrates, unit: "g", color: .orange)
                    MacroRow(label: "Fat", value: nutrition.macros.fat, unit: "g", color: .red)
                    MacroRow(label: "Fiber", value: nutrition.macros.fiber, unit: "g", color: .green)
                    MacroRow(label: "Sugar", value: nutrition.macros.sugar, unit: "g", color: .pink)
                    MacroRow(label: "Sodium", value: nutrition.macros.sodium, unit: "mg", color: .purple)
                }
                .padding()
                .background(Color(UIColor.secondarySystemBackground))
                .cornerRadius(16)
                .padding(.horizontal)
                
                // Health Tags
                if !nutrition.health_tags.isEmpty {
                    VStack(alignment: .leading, spacing: 12) {
                        Text("Health Tags")
                            .font(.headline)
                        
                        FlowLayout(spacing: 8) {
                            ForEach(nutrition.health_tags, id: \.self) { tag in
                                Text(tag)
                                    .font(.caption)
                                    .fontWeight(.medium)
                                    .padding(.horizontal, 12)
                                    .padding(.vertical, 6)
                                    .background(Color.green.opacity(0.15))
                                    .foregroundColor(.green)
                                    .cornerRadius(20)
                            }
                        }
                    }
                    .padding()
                    .background(Color(UIColor.secondarySystemBackground))
                    .cornerRadius(16)
                    .padding(.horizontal)
                }
                
                // Warnings
                if !nutrition.warnings.isEmpty {
                    VStack(alignment: .leading, spacing: 12) {
                        Label("Warnings", systemImage: "exclamationmark.triangle.fill")
                            .font(.headline)
                            .foregroundColor(.orange)
                        
                        ForEach(nutrition.warnings, id: \.self) { warning in
                            HStack(alignment: .top, spacing: 8) {
                                Text("•")
                                    .foregroundColor(.orange)
                                Text(warning)
                                    .font(.subheadline)
                                    .foregroundColor(.secondary)
                            }
                        }
                    }
                    .padding()
                    .background(Color.orange.opacity(0.1))
                    .cornerRadius(16)
                    .padding(.horizontal)
                }
                
                // Disclaimer
                Text("AI-powered analysis. Always verify with nutrition labels when available.")
                    .font(.caption)
                    .foregroundColor(.secondary)
                    .multilineTextAlignment(.center)
                    .padding(.horizontal)
                
                // Done Button
                Button(action: { dismiss() }) {
                    Text("Done")
                        .font(.headline)
                        .foregroundColor(.white)
                        .frame(maxWidth: .infinity)
                        .frame(height: 55)
                        .background(Color.green)
                        .cornerRadius(12)
                }
                .padding(.horizontal)
                .padding(.bottom, 30)
            }
        }
    }
    
    var healthScoreColor: Color {
        if nutrition.health_score >= 70 { return .green }
        if nutrition.health_score >= 40 { return .orange }
        return .red
    }
}

struct MacroRow: View {
    let label: String
    let value: Double
    let unit: String
    let color: Color
    
    var body: some View {
        HStack {
            Circle()
                .fill(color)
                .frame(width: 10, height: 10)
            Text(label)
                .foregroundColor(.secondary)
            Spacer()
            Text("\(String(format: "%.1f", value))\(unit)")
                .fontWeight(.semibold)
        }
    }
}

// Simple Flow Layout for Tags
struct FlowLayout: Layout {
    var spacing: CGFloat = 8
    
    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let result = FlowResult(in: proposal.width ?? 0, subviews: subviews, spacing: spacing)
        return result.size
    }
    
    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        let result = FlowResult(in: bounds.width, subviews: subviews, spacing: spacing)
        for (index, subview) in subviews.enumerated() {
            subview.place(at: CGPoint(x: bounds.minX + result.positions[index].x,
                                      y: bounds.minY + result.positions[index].y),
                         proposal: .unspecified)
        }
    }
    
    struct FlowResult {
        var size: CGSize = .zero
        var positions: [CGPoint] = []
        
        init(in maxWidth: CGFloat, subviews: Subviews, spacing: CGFloat) {
            var x: CGFloat = 0
            var y: CGFloat = 0
            var rowHeight: CGFloat = 0
            
            for subview in subviews {
                let size = subview.sizeThatFits(.unspecified)
                
                if x + size.width > maxWidth && x > 0 {
                    x = 0
                    y += rowHeight + spacing
                    rowHeight = 0
                }
                
                positions.append(CGPoint(x: x, y: y))
                rowHeight = max(rowHeight, size.height)
                x += size.width + spacing
            }
            
            self.size = CGSize(width: maxWidth, height: y + rowHeight)
        }
    }
}

// MARK: - Nutrition History View
struct NutritionHistoryView: View {
    var body: some View {
        VStack(spacing: 20) {
            Image(systemName: "clock.badge.checkmark")
                .font(.system(size: 60))
                .foregroundColor(.green.opacity(0.5))
            
            Text("No History Yet")
                .font(.title2)
                .fontWeight(.bold)
            
            Text("Your scanned food items will appear here")
                .foregroundColor(.secondary)
                .multilineTextAlignment(.center)
        }
        .padding()
    }
}

// MARK: - Data Models
struct FoodNutrition: Codable {
    let food_name: String
    let serving_size: String
    let calories: Int
    let macros: FoodMacros
    let vitamins_minerals: [VitaminMineral]
    let health_score: Int
    let health_tags: [String]
    let warnings: [String]
    let ingredients: [String]
}

struct FoodMacros: Codable {
    let protein: Double
    let carbohydrates: Double
    let fat: Double
    let fiber: Double
    let sugar: Double
    let saturated_fat: Double
    let sodium: Double
    let cholesterol: Double
}

struct VitaminMineral: Codable {
    let name: String
    let amount: String
    let daily_value: Int
}

struct FoodScanResponse: Codable {
    let success: Bool
    let food: FoodNutrition
    let confidence: Double
}

#Preview {
    NutritionView()
}
