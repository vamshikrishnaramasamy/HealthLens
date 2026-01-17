import SwiftUI

struct AddMedicationView: View {
    @Environment(\.dismiss) var dismiss
    @State private var name = ""
    @State private var dosage = ""
    @State private var frequency = "daily"
    @State private var selectedTimes: [Date] = [Calendar.current.date(from: DateComponents(hour: 8, minute: 0))!]
    @State private var isSaving = false
    @State private var errorMessage: String? = nil
    
    let frequencies = [
        ("Once Daily", "daily", 1),
        ("Twice Daily", "twice_daily", 2),
        ("Three Times", "three_times", 3),
        ("Four Times", "four_times", 4)
    ]
    
    var body: some View {
        NavigationView {
            ScrollView {
                VStack(spacing: 25) {
                    // Header Icon
                    ZStack {
                        Circle()
                            .fill(LinearGradient(colors: [.purple, .blue], startPoint: .topLeading, endPoint: .bottomTrailing))
                            .frame(width: 80, height: 80)
                        Image(systemName: "pills.fill")
                            .font(.system(size: 35))
                            .foregroundColor(.white)
                    }
                    .padding(.top, 20)
                    
                    Text("Add New Medication")
                        .font(.title2)
                        .fontWeight(.bold)
                    
                    // Form Fields
                    VStack(spacing: 20) {
                        // Medication Name
                        VStack(alignment: .leading, spacing: 8) {
                            Text("Medication Name")
                                .font(.subheadline)
                                .foregroundColor(.secondary)
                            HStack {
                                Image(systemName: "pill.fill")
                                    .foregroundColor(.purple)
                                TextField("e.g., Aspirin, Ibuprofen", text: $name)
                            }
                            .padding()
                            .background(Color(UIColor.secondarySystemBackground))
                            .cornerRadius(12)
                        }
                        
                        // Dosage
                        VStack(alignment: .leading, spacing: 8) {
                            Text("Dosage")
                                .font(.subheadline)
                                .foregroundColor(.secondary)
                            HStack {
                                Image(systemName: "scalemass.fill")
                                    .foregroundColor(.purple)
                                TextField("e.g., 500mg, 10ml", text: $dosage)
                            }
                            .padding()
                            .background(Color(UIColor.secondarySystemBackground))
                            .cornerRadius(12)
                        }
                        
                        // Frequency Picker
                        VStack(alignment: .leading, spacing: 8) {
                            Text("Frequency")
                                .font(.subheadline)
                                .foregroundColor(.secondary)
                            
                            HStack(spacing: 10) {
                                ForEach(frequencies, id: \.1) { freq in
                                    Button(action: {
                                        HapticManager.shared.selectionFeedback()
                                        frequency = freq.1
                                        updateTimesForFrequency(freq.2)
                                    }) {
                                        Text(freq.0)
                                            .font(.caption)
                                            .fontWeight(.medium)
                                            .padding(.horizontal, 12)
                                            .padding(.vertical, 10)
                                            .background(frequency == freq.1 ? Color.purple : Color(UIColor.secondarySystemBackground))
                                            .foregroundColor(frequency == freq.1 ? .white : .primary)
                                            .cornerRadius(10)
                                    }
                                }
                            }
                        }
                        
                        // Time Pickers
                        VStack(alignment: .leading, spacing: 12) {
                            Text("Dose Times")
                                .font(.subheadline)
                                .foregroundColor(.secondary)
                            
                            ForEach(selectedTimes.indices, id: \.self) { index in
                                HStack {
                                    Image(systemName: "clock.fill")
                                        .foregroundColor(.purple)
                                    Text("Dose \(index + 1)")
                                        .foregroundColor(.secondary)
                                    Spacer()
                                    DatePicker("", selection: $selectedTimes[index], displayedComponents: .hourAndMinute)
                                        .labelsHidden()
                                }
                                .padding()
                                .background(Color(UIColor.secondarySystemBackground))
                                .cornerRadius(12)
                            }
                        }
                    }
                    .padding(.horizontal)
                    
                    if let error = errorMessage {
                        Text(error)
                            .font(.caption)
                            .foregroundColor(.red)
                            .padding(.horizontal)
                    }
                    
                    // Add Button
                    Button(action: saveMedication) {
                        if isSaving {
                            ProgressView()
                                .progressViewStyle(CircularProgressViewStyle(tint: .white))
                        } else {
                            HStack {
                                Image(systemName: "plus.circle.fill")
                                Text("Add Medication")
                            }
                            .font(.headline)
                            .foregroundColor(.white)
                        }
                    }
                    .frame(maxWidth: .infinity)
                    .frame(height: 56)
                    .background(name.isEmpty || dosage.isEmpty ? Color.gray : Color.purple)
                    .cornerRadius(16)
                    .padding(.horizontal)
                    .disabled(name.isEmpty || dosage.isEmpty || isSaving)
                    
                    Spacer()
                }
            }
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Cancel") {
                        dismiss()
                    }
                    .foregroundColor(.purple)
                }
            }
        }
    }
    
    func updateTimesForFrequency(_ count: Int) {
        let baseHours = [8, 12, 17, 21] // 8am, 12pm, 5pm, 9pm
        selectedTimes = (0..<count).map { index in
            Calendar.current.date(from: DateComponents(hour: baseHours[index], minute: 0)) ?? Date()
        }
    }
    
    func saveMedication() {
        isSaving = true
        errorMessage = nil
        HapticManager.shared.lightImpact()
        
        let formatter = DateFormatter()
        formatter.dateFormat = "HH:mm"
        let times = selectedTimes.map { formatter.string(from: $0) }
        
        Task {
            do {
                // Convert times array to comma-separated string
                let timeSlots = times.joined(separator: ",")
                
                try await APIService.shared.addMedication(
                    name: name,
                    dosage: dosage,
                    frequency: frequency,
                    time_slots: timeSlots,
                    instructions: nil
                )
                await MainActor.run {
                    HapticManager.shared.success()
                    isSaving = false
                    dismiss()
                }
            } catch {
                await MainActor.run {
                    HapticManager.shared.error()
                    errorMessage = error.localizedDescription
                    isSaving = false
                }
            }
        }
    }
}
