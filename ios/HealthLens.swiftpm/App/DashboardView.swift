import SwiftUI

struct DashboardView: View {
    @State private var medications: [Medication] = []
    @State private var dailyDoses: [String: DoseGroup] = [:]
    @State private var stats: AdherenceStats? = nil
    @State private var isLoading = true
    @State private var errorMessage: String? = nil
    @State private var showTakeError = false
    @State private var takeErrorMessage = ""
    @State private var showDoseTaken = false
    @State private var showDeleteAlert = false
    @State private var medicationToDelete: Medication? = nil
    @State private var showAddMedication = false
    @ObservedObject var session = SessionManager.shared
    
    var body: some View {
        NavigationView {
            ZStack {
                Color(UIColor.systemBackground).edgesIgnoringSafeArea(.all)
                
                if isLoading {
                    VStack {
                        ProgressView()
                            .scaleEffect(1.5)
                        Text("Syncing your health data...")
                            .foregroundColor(.secondary)
                            .padding(.top)
                    }
                } else if let error = errorMessage {
                    VStack(spacing: 20) {
                        Image(systemName: "exclamationmark.triangle.fill")
                            .font(.system(size: 50))
                            .foregroundColor(.orange)
                        Text(error)
                            .multilineTextAlignment(.center)
                            .padding(.horizontal)
                        Button("Retry") {
                            loadData()
                        }
                        .buttonStyle(.borderedProminent)
                        .tint(.purple)
                    }
                } else {
                    ScrollView {
                        VStack(alignment: .leading, spacing: 25) {
                            // Header
                            HStack {
                                VStack(alignment: .leading) {
                                    Text("Hello, \(session.currentUser?.name.split(separator: " ").first ?? "User")")
                                        .font(.system(size: 34, weight: .bold, design: .rounded))
                                    Text("Your Health Dashboard")
                                        .font(.subheadline)
                                        .foregroundColor(.secondary)
                                }
                                Spacer()
                                Image(systemName: "person.circle.fill")
                                    .resizable()
                                    .frame(width: 45, height: 45)
                                    .foregroundColor(.purple)
                                    .background(Circle().fill(Color.purple.opacity(0.1)))
                            }
                            .padding(.horizontal)
                            
                            // Stats Cards
                            HStack(spacing: 15) {
                                StatCard(title: "Active Meds", value: "\(medications.count)", icon: "pills.fill", color: .blue)
                                StatCard(title: "Adherence", value: "\(Int(stats?.adherence_rate ?? 0))%", icon: "chart.bar.fill", color: .green)
                                StatCard(title: "Streak", value: "\(stats?.current_streak ?? 0)d", icon: "flame.fill", color: .orange)
                            }
                            .padding(.horizontal)
                            
                            // Medications List
                            VStack(alignment: .leading, spacing: 15) {
                                HStack {
                                    Text("Today's Schedule")
                                        .font(.title2)
                                        .fontWeight(.bold)
                                    Spacer()
                                    Button(action: {
                                        HapticManager.shared.lightImpact()
                                        showAddMedication = true
                                    }) {
                                        Image(systemName: "plus.circle.fill")
                                            .font(.title2)
                                            .foregroundColor(.purple)
                                    }
                                    Button(action: loadData) {
                                        Image(systemName: "arrow.clockwise")
                                            .foregroundColor(.purple)
                                    }
                                }
                                .padding(.horizontal)
                                
                                if medications.isEmpty {
                                    EmptyMedicationsView()
                                } else {
                                    VStack(spacing: 15) {
                                        ForEach(medications) { med in
                                            if let group = dailyDoses[String(med.id)] {
                                                MedicationGroupCard(medication: med, group: group, onTake: { doseTime in
                                                    takeDose(med, doseTime: doseTime)
                                                })
                                                .swipeActions(edge: .trailing, allowsFullSwipe: false) {
                                                    Button(role: .destructive) {
                                                        medicationToDelete = med
                                                        showDeleteAlert = true
                                                    } label: {
                                                        Label("Delete", systemImage: "trash")
                                                    }
                                                }
                                            } else {
                                                MedicationCard(medication: med, onTake: { 
                                                    takeDose(med, doseTime: med.times.first ?? "08:00")
                                                })
                                                .swipeActions(edge: .trailing, allowsFullSwipe: false) {
                                                    Button(role: .destructive) {
                                                        medicationToDelete = med
                                                        showDeleteAlert = true
                                                    } label: {
                                                        Label("Delete", systemImage: "trash")
                                                    }
                                                }
                                            }
                                        }
                                    }
                                    .padding(.horizontal)
                                }
                            }
                        }
                        .padding(.vertical)
                    }
                    .refreshable {
                        loadData()
                    }
                }
            }
            .navigationBarHidden(true)
        }
        .onAppear {
            loadData()
        }
        .alert("Error Taking Dose", isPresented: $showTakeError) {
            Button("OK", role: .cancel) { }
        } message: {
            Text(takeErrorMessage)
        }
        .alert("Delete Medication?", isPresented: $showDeleteAlert) {
            Button("Cancel", role: .cancel) { medicationToDelete = nil }
            Button("Delete", role: .destructive) {
                if let med = medicationToDelete {
                    deleteMedication(med)
                }
            }
        } message: {
            Text("Are you sure you want to delete \(medicationToDelete?.name ?? "this medication")? This action cannot be undone.")
        }
        .toast(isShowing: $showDoseTaken, message: "Dose recorded!", icon: "checkmark.circle.fill", color: .green)
        .sheet(isPresented: $showAddMedication) {
            AddMedicationView()
                .onDisappear {
                    loadData() // Refresh after adding medication
                }
        }
    }
    
    func loadData() {
        isLoading = true
        errorMessage = nil
        
        Task {
            do {
                let fetchedMeds = try await APIService.shared.fetchMedications()
                let fetchedStats = try await APIService.shared.fetchStats()
                let fetchedDoses = try await APIService.shared.fetchDosesToday()
                
                await MainActor.run {
                    self.medications = fetchedMeds
                    self.dailyDoses = fetchedDoses
                    self.stats = fetchedStats
                    self.isLoading = false
                }
            } catch {
                print("API Error: \(error)")
                await MainActor.run {
                    errorMessage = "Server Error: \(error.localizedDescription)"
                    isLoading = false
                }
            }
        }
    }
    
    func takeDose(_ med: Medication, doseTime: String) {
        Task {
            do {
                try await APIService.shared.takeDose(medicationId: med.id, doseTime: doseTime)
                // Refresh ALL data after taking dose to ensure UI updates correctly
                let fetchedMeds = try await APIService.shared.fetchMedications()
                let fetchedStats = try await APIService.shared.fetchStats()
                let fetchedDoses = try await APIService.shared.fetchDosesToday()
                await MainActor.run {
                    self.medications = fetchedMeds
                    self.stats = fetchedStats
                    self.dailyDoses = fetchedDoses
                    // Haptic and visual feedback
                    HapticManager.shared.success()
                    withAnimation {
                        self.showDoseTaken = true
                    }
                }
            } catch {
                print("Take dose error: \(error)")
                await MainActor.run {
                    HapticManager.shared.error()
                    self.takeErrorMessage = error.localizedDescription
                    self.showTakeError = true
                }
            }
        }
    }
    
    func deleteMedication(_ med: Medication) {
        Task {
            do {
                try await APIService.shared.deleteMedication(medicationId: med.id)
                await MainActor.run {
                    HapticManager.shared.success()
                    self.medications.removeAll { $0.id == med.id }
                    self.dailyDoses.removeValue(forKey: String(med.id))
                    self.medicationToDelete = nil
                }
            } catch {
                print("Delete medication error: \(error)")
                await MainActor.run {
                    HapticManager.shared.error()
                    self.takeErrorMessage = error.localizedDescription
                    self.showTakeError = true
                    self.medicationToDelete = nil
                }
            }
        }
    }
}

struct StatCard: View {
    let title: String
    let value: String
    let icon: String
    let color: Color
    
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Image(systemName: icon)
                .foregroundColor(color)
                .font(.title3)
            
            Text(value)
                .font(.title2)
                .fontWeight(.bold)
            
            Text(title)
                .font(.caption)
                .foregroundColor(.secondary)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(20)
        .shadow(color: Color.black.opacity(0.05), radius: 10, x: 0, y: 5)
    }
}

struct MedicationGroupCard: View {
    let medication: Medication
    let group: DoseGroup
    let onTake: (String) -> Void
    
    var body: some View {
        VStack(alignment: .leading, spacing: 15) {
            HStack(spacing: 15) {
                ZStack {
                    Circle()
                        .fill(Color.purple.opacity(0.1))
                        .frame(width: 40, height: 40)
                    Image(systemName: "pill.fill")
                        .foregroundColor(.purple)
                }
                
                VStack(alignment: .leading, spacing: 2) {
                    Text(medication.name)
                        .font(.headline)
                    Text(medication.dosage)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }
                Spacer()
                
                Text("\(group.doses_taken)/\(group.daily_doses)")
                    .font(.caption.bold())
                    .padding(.horizontal, 8)
                    .padding(.vertical, 4)
                    .background(Color.purple.opacity(0.1))
                    .foregroundColor(.purple)
                    .cornerRadius(8)
            }
            
            Divider()
            
            ForEach(group.dose_status, id: \.scheduled_time) { dose in
                HStack {
                    Text(dose.scheduled_time)
                        .font(.system(.body, design: .monospaced))
                        .fontWeight(.medium)
                    
                    Spacer()
                    
                    if dose.taken {
                        HStack(spacing: 4) {
                            Image(systemName: "checkmark.circle.fill")
                                .foregroundColor(.green)
                            Text("Taken")
                                .font(.subheadline)
                                .foregroundColor(.green)
                                .fontWeight(.medium)
                        }
                        .padding(.horizontal, 12)
                        .padding(.vertical, 6)
                        .background(Color.green.opacity(0.1))
                        .cornerRadius(10)
                    } else {
                        Button(action: { onTake(dose.scheduled_time) }) {
                            Text("Take Now")
                                .font(.subheadline)
                                .fontWeight(.semibold)
                                .foregroundColor(.white)
                                .padding(.horizontal, 16)
                                .padding(.vertical, 8)
                                .background(Color.purple)
                                .cornerRadius(12)
                        }
                    }
                }
            }
        }
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(20)
        .shadow(color: Color.black.opacity(0.05), radius: 10, x: 0, y: 5)
    }
}

struct MedicationCard: View {
    let medication: Medication
    let onTake: () -> Void
    
    var body: some View {
        HStack(spacing: 15) {
            ZStack {
                Circle()
                    .fill(Color.purple.opacity(0.1))
                    .frame(width: 50, height: 50)
                Image(systemName: "pill.fill")
                    .foregroundColor(.purple)
            }
            
            VStack(alignment: .leading, spacing: 4) {
                Text(medication.name)
                    .font(.headline)
                Text("\(medication.dosage) • \(medication.times.joined(separator: ", "))")
                    .font(.subheadline)
                    .foregroundColor(.secondary)
            }
            
            Spacer()
            
            Button(action: onTake) {
                Text("Take Now")
                    .font(.subheadline)
                    .fontWeight(.semibold)
                    .foregroundColor(.white)
                    .padding(.horizontal, 16)
                    .padding(.vertical, 8)
                    .background(Color.purple)
                    .cornerRadius(12)
            }
        }
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(20)
        .shadow(color: Color.black.opacity(0.05), radius: 10, x: 0, y: 5)
    }
}

struct EmptyMedicationsView: View {
    var body: some View {
        VStack(spacing: 20) {
            Image(systemName: "pills.circle")
                .font(.system(size: 60))
                .foregroundColor(.gray.opacity(0.3))
            Text("No medications added yet")
                .foregroundColor(.secondary)
            Button("Add First Medication") {
                // Navigate to scan
            }
            .buttonStyle(.borderedProminent)
            .tint(.purple)
        }
        .frame(maxWidth: .infinity)
        .padding(.vertical, 40)
    }
}
