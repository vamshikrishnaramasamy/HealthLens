import SwiftUI
import PhotosUI

struct ScannerView: View {
    @State private var isScanning = false
    @State private var scanResult: Medication? = nil
    @State private var showResult = false
    @State private var selectedItem: PhotosPickerItem? = nil
    @State private var selectedImage: UIImage? = nil
    @State private var showAlert = false
    @State private var alertMessage = ""
    @State private var scanBarAtTop = true
    @State private var showCamera = false
    
    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: 30) {
                Text("Scan Your Medication")
                    .font(.title)
                    .fontWeight(.bold)
                
                Text("Point your camera at a pill or prescription to identify it instantly.")
                    .font(.subheadline)
                    .foregroundColor(.secondary)
                    .multilineTextAlignment(.center)
                if let image = selectedImage {
                    Image(uiImage: image)
                        .resizable()
                        .scaledToFit()
                        .cornerRadius(12)
                        .shadow(radius: 5)
                        .overlay(
                            Group {
                                if isScanning {
                                    ZStack {
                                        Color.black.opacity(0.4)
                                        VStack(spacing: 15) {
                                            ProgressView()
                                                .scaleEffect(1.5)
                                                .progressViewStyle(CircularProgressViewStyle(tint: .white))
                                            Text("Analyzing...")
                                                .foregroundColor(.white)
                                                .font(.headline)
                                        }
                                    }
                                    .cornerRadius(12)
                                }
                            }
                        )
                        .padding(.horizontal)
                } else {
                    RoundedRectangle(cornerRadius: 12)
                        .fill(Color(UIColor.secondarySystemBackground))
                        .frame(height: 250)
                        .overlay(
                            VStack(spacing: 12) {
                                Image(systemName: "camera")
                                    .font(.system(size: 40))
                                    .foregroundColor(.secondary)
                                Text("No Image Selected")
                                    .foregroundColor(.secondary)
                            }
                        )
                        .padding(.horizontal)
                }


                
                // Two rows of buttons
                VStack(spacing: 12) {
                    HStack(spacing: 12) {
                        // Take Photo Button
                        Button(action: {
                            HapticManager.shared.lightImpact()
                            // Delay slightly to allow button animation to finish and prevent UI freeze
                            DispatchQueue.main.async {
                                showCamera = true
                            }
                        }) {
                            Label("Take Photo", systemImage: "camera.fill")
                                .font(.headline)
                                .foregroundColor(.white)
                                .padding()
                                .frame(maxWidth: .infinity)
                                .background(Color.purple)
                                .cornerRadius(16)
                        }
                        
                        // Choose from Library
                        PhotosPicker(selection: $selectedItem, matching: .images) {
                            Label("Library", systemImage: "photo.on.rectangle")
                                .font(.headline)
                                .foregroundColor(.purple)
                                .padding()
                                .frame(maxWidth: .infinity)
                                .background(Color.purple.opacity(0.1))
                                .cornerRadius(16)
                        }
                    }
                    
                    // Scan Button
                    Button(action: {
                        HapticManager.shared.lightImpact()
                        startScan()
                    }) {
                        Label("Scan Now", systemImage: "bolt.fill")
                            .font(.headline)
                            .foregroundColor(.white)
                            .padding()
                            .frame(maxWidth: .infinity)
                            .background(selectedImage == nil ? Color.gray : Color.green)
                            .cornerRadius(16)
                    }
                    .disabled(selectedImage == nil || isScanning)
                }
                .padding(.horizontal)
                
                Spacer()
            }
            .padding(.bottom, 20)
        }
        .navigationTitle("AI Scanner")
            .onChange(of: selectedItem) { newItem in
                Task {
                    if let data = try? await newItem?.loadTransferable(type: Data.self),
                       let uiImage = UIImage(data: data) {
                        selectedImage = uiImage
                    }
                }
            }
            .alert("Scanning Error", isPresented: $showAlert) {
                Button("OK", role: .cancel) {}
            } message: {
                Text(alertMessage)
            }
            .sheet(isPresented: $showResult) {
                if let result = scanResult {
                    ScanResultView(medication: result)
                }
            }
            .fullScreenCover(isPresented: $showCamera) {
                CameraPicker(image: $selectedImage)
                    .ignoresSafeArea()
            }
        }
    }
    

    
    func startScan() {
        guard let image = selectedImage else { return }
        isScanning = true
        scanBarAtTop = true
        
        Task {
            do {
                let result = try await APIService.shared.scanPill(image: image)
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
                    print("Scan error: \(error)")
                }
            }
        }
    }
}

struct ScanResultView: View {
    let medication: Medication
    @Environment(\.dismiss) var dismiss
    @State private var isSaving = false
    @State private var showAlert = false
    @State private var alertMessage = ""
    
    // Schedule Configuration
    @State private var frequency: String = "daily"
    @State private var selectedTimes: [Date] = [Calendar.current.date(from: DateComponents(hour: 8, minute: 0))!]
    @State private var showTimePicker = false
    
    let frequencies = [
        ("Once Daily", "daily", 1),
        ("Twice Daily", "twice_daily", 2),
        ("Three Times", "three_times", 3),
        ("Four Times", "four_times", 4)
    ]
    
    // Check if medication was successfully identified
    var isIdentified: Bool {
        let name = medication.name.lowercased()
        return !name.contains("unknown") && 
               !name.contains("unable") && 
               !name.contains("could not") &&
               !name.isEmpty &&
               name != "n/a"
    }
    
    var body: some View {
        ScrollView {
            VStack(spacing: 25) {
                Capsule()
                    .fill(Color.secondary.opacity(0.3))
                    .frame(width: 40, height: 6)
                    .padding(.top)
                
                // Conditional header based on identification success
                if isIdentified {
                    Image(systemName: "checkmark.circle.fill")
                        .font(.system(size: 60))
                        .foregroundColor(.green)
                    
                    VStack(spacing: 8) {
                        Text("Medication Identified!")
                            .font(.title2)
                            .fontWeight(.bold)
                        Text("Gemini AI has identified your medicine")
                            .foregroundColor(.secondary)
                    }
                } else {
                    Image(systemName: "questionmark.circle.fill")
                        .font(.system(size: 60))
                        .foregroundColor(.orange)
                    
                    VStack(spacing: 8) {
                        Text("Could Not Identify")
                            .font(.title2)
                            .fontWeight(.bold)
                        Text("Please try a clearer photo or add manually")
                            .foregroundColor(.secondary)
                            .multilineTextAlignment(.center)
                    }
                }
                
                // Result Details
                VStack(alignment: .leading, spacing: 15) {
                    ResultRow(label: "Name", value: medication.name)
                    ResultRow(label: "Dosage", value: medication.dosage)
                }
                .padding()
                .background(Color.black.opacity(0.05))
                .cornerRadius(20)
                .padding(.horizontal)
                
                // Schedule Configuration Section
                VStack(alignment: .leading, spacing: 20) {
                    Text("Store in My Schedule")
                        .font(.headline)
                        .padding(.horizontal)
                    
                    VStack(alignment: .leading, spacing: 15) {
                        Text("How many times a day?")
                            .font(.subheadline)
                            .foregroundColor(.secondary)
                        
                        Picker("Frequency", selection: $frequency) {
                            ForEach(frequencies, id: \.1) { label, value, count in
                                Text(label).tag(value)
                            }
                        }
                        .pickerStyle(.segmented)
                        .onChange(of: frequency) { newValue in
                            updateTimesForFrequency(newValue)
                        }
                        
                        Divider()
                        
                        Text("At what times?")
                            .font(.subheadline)
                            .foregroundColor(.secondary)
                        
                        ForEach(0..<selectedTimes.count, id: \.self) { index in
                            DatePicker("Dose \(index + 1)", selection: $selectedTimes[index], displayedComponents: .hourAndMinute)
                        }
                    }
                    .padding()
                    .background(Color(UIColor.secondarySystemBackground))
                    .cornerRadius(20)
                    .shadow(color: .black.opacity(0.05), radius: 10)
                    .padding(.horizontal)
                }
                
                VStack(spacing: 5) {
                    Text("AI can make mistakes.")
                        .font(.caption)
                        .fontWeight(.bold)
                    Text("Always verify medication details with a medical professional.")
                        .font(.caption)
                        .foregroundColor(.secondary)
                        .multilineTextAlignment(.center)
                }
                .padding(.horizontal)
                .padding(.bottom, 10)
                
                Button(action: {
                    HapticManager.shared.lightImpact()
                    saveMedication()
                }) {
                    if isSaving {
                        ProgressView()
                            .progressViewStyle(CircularProgressViewStyle(tint: .white))
                    } else {
                        Text("Confirm and Add to Schedule")
                            .font(.headline)
                            .foregroundColor(.white)
                    }
                }
                .frame(maxWidth: .infinity)
                .frame(height: 56)
                .background(Color.purple)
                .cornerRadius(16)
                .padding(.horizontal)
                .disabled(isSaving)
                .padding(.bottom, 30)
            }
        }
        .background(Color(UIColor.systemBackground))
        .alert("Error Saving", isPresented: $showAlert) {
            Button("OK", role: .cancel) {}
        } message: {
            Text(alertMessage)
        }
    }
    
    func updateTimesForFrequency(_ freq: String) {
        let count: Int
        switch freq {
        case "daily": count = 1
        case "twice_daily": count = 2
        case "three_times": count = 3
        case "four_times": count = 4
        default: count = 1
        }
        
        // Reset or adjust times based on count
        var newTimes: [Date] = []
        let hours = [8, 20, 14, 12] // Defaults
        for i in 0..<count {
            if i < selectedTimes.count {
                newTimes.append(selectedTimes[i])
            } else {
                let hour = hours[i % hours.count]
                newTimes.append(Calendar.current.date(from: DateComponents(hour: hour, minute: 0))!)
            }
        }
        selectedTimes = newTimes.sorted()
    }
    
    func saveMedication() {
        isSaving = true
        
        let formatter = DateFormatter()
        formatter.dateFormat = "HH:mm"
        let timeStrings = selectedTimes.map { formatter.string(from: $0) }
        
        let timeSlotsJson: String
        do {
            let data = try JSONEncoder().encode(timeStrings)
            timeSlotsJson = String(data: data, encoding: .utf8) ?? "[\"08:00\"]"
        } catch {
            timeSlotsJson = "[\"08:00\"]"
        }
        
        Task {
            do {
                try await APIService.shared.addMedication(
                    name: medication.name,
                    dosage: medication.dosage,
                    frequency: frequency,
                    time_slots: timeSlotsJson,
                    instructions: medication.instructions
                )
                await MainActor.run {
                    isSaving = false
                    dismiss()
                }
            } catch {
                await MainActor.run {
                    isSaving = false
                    alertMessage = error.localizedDescription
                    showAlert = true
                }
            }
        }
    }
}

struct ResultRow: View {
    let label: String
    let value: String
    
    var body: some View {
        HStack {
            Text(label)
                .foregroundColor(.secondary)
            Spacer()
            Text(value)
                .fontWeight(.bold)
        }
    }
}

// MARK: - Camera Picker

struct CameraPicker: UIViewControllerRepresentable {
    @Binding var image: UIImage?
    @Environment(\.dismiss) var dismiss
    
    func makeUIViewController(context: Context) -> UIImagePickerController {
        let picker = UIImagePickerController()
        picker.delegate = context.coordinator
        picker.sourceType = .camera
        picker.cameraCaptureMode = .photo
        picker.allowsEditing = false
        return picker
    }
    
    func updateUIViewController(_ uiViewController: UIImagePickerController, context: Context) {}
    
    func makeCoordinator() -> Coordinator {
        Coordinator(self)
    }
    
    class Coordinator: NSObject, UIImagePickerControllerDelegate, UINavigationControllerDelegate {
        let parent: CameraPicker
        
        init(_ parent: CameraPicker) {
            self.parent = parent
        }
        
        func imagePickerController(_ picker: UIImagePickerController, didFinishPickingMediaWithInfo info: [UIImagePickerController.InfoKey: Any]) {
            if let uiImage = info[.originalImage] as? UIImage {
                parent.image = uiImage
            }
            parent.dismiss()
        }
        
        func imagePickerControllerDidCancel(_ picker: UIImagePickerController) {
            parent.dismiss()
        }
    }
}
