import SwiftUI

struct MedicalHistoryView: View {
    @State private var conditions: [MedicalCondition] = []
    @State private var allergies: [AllergyRecord] = []
    @State private var surgeries: [SurgeryRecord] = []
    @State private var immunizations: [ImmunizationRecord] = []
    
    @State private var isLoading = true
    @State private var showAddCondition = false
    @State private var showAddAllergy = false
    @State private var showAddSurgery = false
    @State private var showAddImmunization = false
    
    @State private var errorMessage: String?
    
    var body: some View {
        ScrollView {
            VStack(spacing: 20) {
                // Header
                VStack(spacing: 8) {
                    Image(systemName: "heart.text.square.fill")
                        .font(.system(size: 50))
                        .foregroundStyle(
                            LinearGradient(colors: [.pink, .red], startPoint: .topLeading, endPoint: .bottomTrailing)
                        )
                    
                    Text("Medical History")
                        .font(.title)
                        .fontWeight(.bold)
                    
                    Text("Your complete health record")
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }
                .padding(.top, 20)
                
                if isLoading {
                    ProgressView("Loading records...")
                        .padding(40)
                } else {
                    // Allergies Section (Important - show first)
                    SectionCard(
                        title: "Allergies",
                        icon: "exclamationmark.triangle.fill",
                        iconColor: .red,
                        count: allergies.count,
                        onAdd: { showAddAllergy = true }
                    ) {
                        if allergies.isEmpty {
                            EmptyStateView(message: "No allergies recorded", icon: "checkmark.shield")
                        } else {
                            ForEach(allergies) { allergy in
                                AllergyRow(allergy: allergy, onDelete: { deleteAllergy(allergy) })
                            }
                        }
                    }
                    
                    // Medical Conditions
                    SectionCard(
                        title: "Medical Conditions",
                        icon: "stethoscope",
                        iconColor: .blue,
                        count: conditions.count,
                        onAdd: { showAddCondition = true }
                    ) {
                        if conditions.isEmpty {
                            EmptyStateView(message: "No conditions recorded", icon: "heart.fill")
                        } else {
                            ForEach(conditions) { condition in
                                ConditionRow(condition: condition, onDelete: { deleteCondition(condition) })
                            }
                        }
                    }
                    
                    // Surgeries
                    SectionCard(
                        title: "Surgical History",
                        icon: "bandage.fill",
                        iconColor: .orange,
                        count: surgeries.count,
                        onAdd: { showAddSurgery = true }
                    ) {
                        if surgeries.isEmpty {
                            EmptyStateView(message: "No surgeries recorded", icon: "bandage")
                        } else {
                            ForEach(surgeries) { surgery in
                                SurgeryRow(surgery: surgery, onDelete: { deleteSurgery(surgery) })
                            }
                        }
                    }
                    
                    // Immunizations
                    SectionCard(
                        title: "Immunizations",
                        icon: "syringe.fill",
                        iconColor: .green,
                        count: immunizations.count,
                        onAdd: { showAddImmunization = true }
                    ) {
                        if immunizations.isEmpty {
                            EmptyStateView(message: "No immunizations recorded", icon: "syringe")
                        } else {
                            ForEach(immunizations) { imm in
                                ImmunizationRow(immunization: imm, onDelete: { deleteImmunization(imm) })
                            }
                        }
                    }
                }
            }
            .padding()
        }
        .navigationTitle("Medical History")
        .navigationBarTitleDisplayMode(.inline)
        .onAppear { loadData() }
        .sheet(isPresented: $showAddCondition) {
            AddConditionSheet(onSave: { condition in
                conditions.insert(condition, at: 0)
            })
        }
        .sheet(isPresented: $showAddAllergy) {
            AddAllergySheet(onSave: { allergy in
                allergies.insert(allergy, at: 0)
            })
        }
        .sheet(isPresented: $showAddSurgery) {
            AddSurgerySheet(onSave: { surgery in
                surgeries.insert(surgery, at: 0)
            })
        }
        .sheet(isPresented: $showAddImmunization) {
            AddImmunizationSheet(onSave: { imm in
                immunizations.insert(imm, at: 0)
            })
        }
    }
    
    private func loadData() {
        isLoading = true
        
        Task {
            do {
                let summary = try await HealthRecordsService.shared.fetchSummary()
                await MainActor.run {
                    self.conditions = summary.conditions
                    self.allergies = summary.allergies
                    self.surgeries = summary.surgeries
                    self.immunizations = summary.immunizations
                    self.isLoading = false
                }
            } catch {
                await MainActor.run {
                    self.errorMessage = error.localizedDescription
                    self.isLoading = false
                }
            }
        }
    }
    
    private func deleteCondition(_ condition: MedicalCondition) {
        Task {
            try? await HealthRecordsService.shared.deleteCondition(id: condition.id)
            await MainActor.run {
                conditions.removeAll { $0.id == condition.id }
            }
        }
    }
    
    private func deleteAllergy(_ allergy: AllergyRecord) {
        Task {
            try? await HealthRecordsService.shared.deleteAllergy(id: allergy.id)
            await MainActor.run {
                allergies.removeAll { $0.id == allergy.id }
            }
        }
    }
    
    private func deleteSurgery(_ surgery: SurgeryRecord) {
        Task {
            try? await HealthRecordsService.shared.deleteSurgery(id: surgery.id)
            await MainActor.run {
                surgeries.removeAll { $0.id == surgery.id }
            }
        }
    }
    
    private func deleteImmunization(_ imm: ImmunizationRecord) {
        Task {
            try? await HealthRecordsService.shared.deleteImmunization(id: imm.id)
            await MainActor.run {
                immunizations.removeAll { $0.id == imm.id }
            }
        }
    }
}

// MARK: - Section Card

struct SectionCard<Content: View>: View {
    let title: String
    let icon: String
    let iconColor: Color
    let count: Int
    let onAdd: () -> Void
    @ViewBuilder let content: Content
    
    var body: some View {
        VStack(alignment: .leading, spacing: 15) {
            HStack {
                Image(systemName: icon)
                    .font(.title2)
                    .foregroundColor(iconColor)
                
                Text(title)
                    .font(.headline)
                
                Spacer()
                
                Text("\(count)")
                    .font(.caption)
                    .fontWeight(.bold)
                    .padding(.horizontal, 10)
                    .padding(.vertical, 4)
                    .background(iconColor.opacity(0.2))
                    .foregroundColor(iconColor)
                    .cornerRadius(10)
                
                Button(action: onAdd) {
                    Image(systemName: "plus.circle.fill")
                        .font(.title2)
                        .foregroundColor(.purple)
                }
            }
            
            content
        }
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(16)
    }
}

// MARK: - Row Views

struct ConditionRow: View {
    let condition: MedicalCondition
    let onDelete: () -> Void
    
    var body: some View {
        HStack {
            VStack(alignment: .leading, spacing: 4) {
                Text(condition.name)
                    .font(.subheadline)
                    .fontWeight(.medium)
                
                HStack {
                    StatusBadge(status: condition.status)
                    
                    if let date = condition.diagnosisDate {
                        Text("Since \(date)")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                }
            }
            
            Spacer()
            
            Button(action: onDelete) {
                Image(systemName: "trash")
                    .foregroundColor(.red)
            }
        }
        .padding(.vertical, 8)
    }
}

struct AllergyRow: View {
    let allergy: AllergyRecord
    let onDelete: () -> Void
    
    var severityColor: Color {
        switch allergy.severity.lowercased() {
        case "life-threatening": return .red
        case "severe": return .orange
        case "moderate": return .yellow
        default: return .green
        }
    }
    
    var body: some View {
        HStack {
            Circle()
                .fill(severityColor)
                .frame(width: 10, height: 10)
            
            VStack(alignment: .leading, spacing: 4) {
                Text(allergy.allergen)
                    .font(.subheadline)
                    .fontWeight(.medium)
                
                if let reaction = allergy.reaction {
                    Text("Reaction: \(reaction)")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
            }
            
            Spacer()
            
            Text(allergy.severity.capitalized)
                .font(.caption2)
                .fontWeight(.bold)
                .padding(.horizontal, 8)
                .padding(.vertical, 4)
                .background(severityColor.opacity(0.2))
                .cornerRadius(6)
            
            Button(action: onDelete) {
                Image(systemName: "trash")
                    .foregroundColor(.red)
            }
        }
        .padding(.vertical, 8)
    }
}

struct SurgeryRow: View {
    let surgery: SurgeryRecord
    let onDelete: () -> Void
    
    var body: some View {
        HStack {
            VStack(alignment: .leading, spacing: 4) {
                Text(surgery.procedureName)
                    .font(.subheadline)
                    .fontWeight(.medium)
                
                HStack {
                    if let date = surgery.surgeryDate {
                        Text(date)
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                    if let hospital = surgery.hospital {
                        Text("• \(hospital)")
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                }
            }
            
            Spacer()
            
            Button(action: onDelete) {
                Image(systemName: "trash")
                    .foregroundColor(.red)
            }
        }
        .padding(.vertical, 8)
    }
}

struct ImmunizationRow: View {
    let immunization: ImmunizationRecord
    let onDelete: () -> Void
    
    var body: some View {
        HStack {
            VStack(alignment: .leading, spacing: 4) {
                Text(immunization.vaccineName)
                    .font(.subheadline)
                    .fontWeight(.medium)
                
                if let date = immunization.dateAdministered {
                    Text("Administered: \(date)")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
            }
            
            Spacer()
            
            if immunization.nextDoseDue != nil {
                Image(systemName: "calendar.badge.clock")
                    .foregroundColor(.orange)
            }
            
            Button(action: onDelete) {
                Image(systemName: "trash")
                    .foregroundColor(.red)
            }
        }
        .padding(.vertical, 8)
    }
}

struct StatusBadge: View {
    let status: String
    
    var color: Color {
        switch status.lowercased() {
        case "active", "chronic": return .red
        case "resolved": return .green
        default: return .gray
        }
    }
    
    var body: some View {
        Text(status.capitalized)
            .font(.caption2)
            .fontWeight(.bold)
            .padding(.horizontal, 8)
            .padding(.vertical, 4)
            .background(color.opacity(0.2))
            .foregroundColor(color)
            .cornerRadius(6)
    }
}

struct EmptyStateView: View {
    let message: String
    let icon: String
    
    var body: some View {
        HStack {
            Image(systemName: icon)
                .foregroundColor(.green)
            Text(message)
                .font(.subheadline)
                .foregroundColor(.secondary)
        }
        .padding()
    }
}

// MARK: - Add Sheets

struct AddConditionSheet: View {
    @Environment(\.dismiss) var dismiss
    let onSave: (MedicalCondition) -> Void
    
    @State private var name = ""
    @State private var status = "active"
    @State private var diagnosisDate = Date()
    @State private var notes = ""
    @State private var isLoading = false
    
    var body: some View {
        NavigationStack {
            Form {
                Section("Condition Details") {
                    TextField("Condition Name", text: $name)
                    
                    Picker("Status", selection: $status) {
                        Text("Active").tag("active")
                        Text("Chronic").tag("chronic")
                        Text("Resolved").tag("resolved")
                    }
                    
                    DatePicker("Diagnosis Date", selection: $diagnosisDate, displayedComponents: .date)
                }
                
                Section("Notes") {
                    TextEditor(text: $notes)
                        .frame(height: 100)
                }
            }
            .navigationTitle("Add Condition")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Save") { save() }
                        .disabled(name.isEmpty || isLoading)
                }
            }
        }
    }
    
    private func save() {
        isLoading = true
        Task {
            do {
                let condition = try await HealthRecordsService.shared.addCondition(
                    name: name,
                    status: status,
                    diagnosisDate: diagnosisDate,
                    notes: notes.isEmpty ? nil : notes
                )
                await MainActor.run {
                    onSave(condition)
                    dismiss()
                }
            } catch {
                isLoading = false
            }
        }
    }
}

struct AddAllergySheet: View {
    @Environment(\.dismiss) var dismiss
    let onSave: (AllergyRecord) -> Void
    
    @State private var allergen = ""
    @State private var reaction = ""
    @State private var severity = "moderate"
    @State private var notes = ""
    @State private var isLoading = false
    
    var body: some View {
        NavigationStack {
            Form {
                Section("Allergy Details") {
                    TextField("Allergen (e.g., Penicillin)", text: $allergen)
                    TextField("Reaction (e.g., Hives)", text: $reaction)
                    
                    Picker("Severity", selection: $severity) {
                        Text("Mild").tag("mild")
                        Text("Moderate").tag("moderate")
                        Text("Severe").tag("severe")
                        Text("Life-Threatening").tag("life-threatening")
                    }
                }
                
                Section("Notes") {
                    TextEditor(text: $notes)
                        .frame(height: 100)
                }
            }
            .navigationTitle("Add Allergy")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Save") { save() }
                        .disabled(allergen.isEmpty || isLoading)
                }
            }
        }
    }
    
    private func save() {
        isLoading = true
        Task {
            do {
                let allergy = try await HealthRecordsService.shared.addAllergy(
                    allergen: allergen,
                    reaction: reaction.isEmpty ? nil : reaction,
                    severity: severity,
                    notes: notes.isEmpty ? nil : notes
                )
                await MainActor.run {
                    onSave(allergy)
                    dismiss()
                }
            } catch {
                isLoading = false
            }
        }
    }
}

struct AddSurgerySheet: View {
    @Environment(\.dismiss) var dismiss
    let onSave: (SurgeryRecord) -> Void
    
    @State private var procedureName = ""
    @State private var surgeryDate = Date()
    @State private var hospital = ""
    @State private var surgeon = ""
    @State private var notes = ""
    @State private var isLoading = false
    
    var body: some View {
        NavigationStack {
            Form {
                Section("Surgery Details") {
                    TextField("Procedure Name", text: $procedureName)
                    DatePicker("Surgery Date", selection: $surgeryDate, displayedComponents: .date)
                    TextField("Hospital/Facility", text: $hospital)
                    TextField("Surgeon", text: $surgeon)
                }
                
                Section("Notes") {
                    TextEditor(text: $notes)
                        .frame(height: 100)
                }
            }
            .navigationTitle("Add Surgery")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Save") { save() }
                        .disabled(procedureName.isEmpty || isLoading)
                }
            }
        }
    }
    
    private func save() {
        isLoading = true
        Task {
            do {
                let surgery = try await HealthRecordsService.shared.addSurgery(
                    procedureName: procedureName,
                    surgeryDate: surgeryDate,
                    hospital: hospital.isEmpty ? nil : hospital,
                    surgeon: surgeon.isEmpty ? nil : surgeon,
                    notes: notes.isEmpty ? nil : notes
                )
                await MainActor.run {
                    onSave(surgery)
                    dismiss()
                }
            } catch {
                isLoading = false
            }
        }
    }
}

struct AddImmunizationSheet: View {
    @Environment(\.dismiss) var dismiss
    let onSave: (ImmunizationRecord) -> Void
    
    @State private var vaccineName = ""
    @State private var dateAdministered = Date()
    @State private var provider = ""
    @State private var lotNumber = ""
    @State private var notes = ""
    @State private var isLoading = false
    
    var body: some View {
        NavigationStack {
            Form {
                Section("Immunization Details") {
                    TextField("Vaccine Name (e.g., COVID-19)", text: $vaccineName)
                    DatePicker("Date Administered", selection: $dateAdministered, displayedComponents: .date)
                    TextField("Healthcare Provider", text: $provider)
                    TextField("Lot Number (optional)", text: $lotNumber)
                }
                
                Section("Notes") {
                    TextEditor(text: $notes)
                        .frame(height: 100)
                }
            }
            .navigationTitle("Add Immunization")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Save") { save() }
                        .disabled(vaccineName.isEmpty || isLoading)
                }
            }
        }
    }
    
    private func save() {
        isLoading = true
        Task {
            do {
                let imm = try await HealthRecordsService.shared.addImmunization(
                    vaccineName: vaccineName,
                    dateAdministered: dateAdministered,
                    provider: provider.isEmpty ? nil : provider,
                    lotNumber: lotNumber.isEmpty ? nil : lotNumber,
                    notes: notes.isEmpty ? nil : notes
                )
                await MainActor.run {
                    onSave(imm)
                    dismiss()
                }
            } catch {
                isLoading = false
            }
        }
    }
}

// MARK: - Models

struct MedicalCondition: Identifiable, Codable {
    let id: Int
    let name: String
    let diagnosisDate: String?
    let status: String
    let notes: String?
    let icdCode: String?
    
    enum CodingKeys: String, CodingKey {
        case id, name, status, notes
        case diagnosisDate = "diagnosis_date"
        case icdCode = "icd_code"
    }
}

struct AllergyRecord: Identifiable, Codable {
    let id: Int
    let allergen: String
    let reaction: String?
    let severity: String
    let discoveredDate: String?
    let notes: String?
    
    enum CodingKeys: String, CodingKey {
        case id, allergen, reaction, severity, notes
        case discoveredDate = "discovered_date"
    }
}

struct SurgeryRecord: Identifiable, Codable {
    let id: Int
    let procedureName: String
    let surgeryDate: String?
    let hospital: String?
    let surgeon: String?
    let notes: String?
    
    enum CodingKeys: String, CodingKey {
        case id, hospital, surgeon, notes
        case procedureName = "procedure_name"
        case surgeryDate = "surgery_date"
    }
}

struct ImmunizationRecord: Identifiable, Codable {
    let id: Int
    let vaccineName: String
    let dateAdministered: String?
    let provider: String?
    let lotNumber: String?
    let nextDoseDue: String?
    let notes: String?
    
    enum CodingKeys: String, CodingKey {
        case id, provider, notes
        case vaccineName = "vaccine_name"
        case dateAdministered = "date_administered"
        case lotNumber = "lot_number"
        case nextDoseDue = "next_dose_due"
    }
}

struct HealthSummary {
    let conditions: [MedicalCondition]
    let allergies: [AllergyRecord]
    let surgeries: [SurgeryRecord]
    let immunizations: [ImmunizationRecord]
}
