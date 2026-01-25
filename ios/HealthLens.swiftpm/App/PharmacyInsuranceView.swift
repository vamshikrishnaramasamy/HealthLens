import SwiftUI

struct PharmacyInsuranceView: View {
    @State private var pharmacy: PharmacyRecord?
    @State private var insuranceList: [InsuranceRecord] = []
    @State private var connectedProviders: [HealthProvider] = []
    
    @State private var isLoading = true
    @State private var showEditPharmacy = false
    @State private var showAddInsurance = false
    @State private var showConnectProvider = false
    
    var body: some View {
        ScrollView {
            VStack(spacing: 20) {
                // Header
                VStack(spacing: 8) {
                    Image(systemName: "cross.case.fill")
                        .font(.system(size: 50))
                        .foregroundStyle(
                            LinearGradient(colors: [.blue, .purple], startPoint: .topLeading, endPoint: .bottomTrailing)
                        )
                    
                    Text("Pharmacy & Insurance")
                        .font(.title)
                        .fontWeight(.bold)
                    
                    Text("Manage your healthcare information")
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }
                .padding(.top, 20)
                
                if isLoading {
                    ProgressView("Loading...")
                        .padding(40)
                } else {
                    // Pharmacy Section
                    PharmacyCard(pharmacy: pharmacy, onEdit: { showEditPharmacy = true })
                    
                    // Insurance Section
                    InsuranceSection(
                        insuranceList: insuranceList,
                        onAdd: { showAddInsurance = true },
                        onDelete: deleteInsurance
                    )
                    
                    // Health Provider Connections
                    ProviderConnectionsSection(
                        providers: connectedProviders,
                        onConnect: { showConnectProvider = true },
                        onSync: syncProvider,
                        onDisconnect: disconnectProvider
                    )
                }
            }
            .padding()
        }
        .navigationTitle("Pharmacy & Insurance")
        .navigationBarTitleDisplayMode(.inline)
        .onAppear { loadData() }
        .sheet(isPresented: $showEditPharmacy) {
            EditPharmacySheet(pharmacy: pharmacy) { newPharmacy in
                self.pharmacy = newPharmacy
            }
        }
        .sheet(isPresented: $showAddInsurance) {
            AddInsuranceSheet { insurance in
                self.insuranceList.insert(insurance, at: 0)
            }
        }
        .sheet(isPresented: $showConnectProvider) {
            ConnectProviderSheet { provider in
                self.connectedProviders.insert(provider, at: 0)
            }
        }
    }
    
    private func loadData() {
        isLoading = true
        Task {
            do {
                async let pharmacyTask = HealthRecordsService.shared.fetchPharmacy()
                async let insuranceTask = HealthRecordsService.shared.fetchInsurance()
                async let providersTask = HealthRecordsService.shared.fetchProviders()
                
                let (ph, ins, prov) = try await (pharmacyTask, insuranceTask, providersTask)
                
                await MainActor.run {
                    self.pharmacy = ph
                    self.insuranceList = ins
                    self.connectedProviders = prov
                    self.isLoading = false
                }
            } catch {
                await MainActor.run {
                    self.isLoading = false
                }
            }
        }
    }
    
    private func deleteInsurance(_ insurance: InsuranceRecord) {
        Task {
            try? await HealthRecordsService.shared.deleteInsurance(id: insurance.id)
            await MainActor.run {
                insuranceList.removeAll { $0.id == insurance.id }
            }
        }
    }
    
    private func syncProvider(_ provider: HealthProvider) {
        Task {
            if let updated = try? await HealthRecordsService.shared.syncProvider(id: provider.id) {
                await MainActor.run {
                    if let index = connectedProviders.firstIndex(where: { $0.id == provider.id }) {
                        connectedProviders[index] = updated
                    }
                }
            }
        }
    }
    
    private func disconnectProvider(_ provider: HealthProvider) {
        Task {
            try? await HealthRecordsService.shared.disconnectProvider(id: provider.id)
            await MainActor.run {
                connectedProviders.removeAll { $0.id == provider.id }
            }
        }
    }
}

// MARK: - Pharmacy Card

struct PharmacyCard: View {
    let pharmacy: PharmacyRecord?
    let onEdit: () -> Void
    
    var body: some View {
        VStack(alignment: .leading, spacing: 15) {
            HStack {
                Image(systemName: "pills.fill")
                    .font(.title2)
                    .foregroundColor(.green)
                
                Text("Preferred Pharmacy")
                    .font(.headline)
                
                Spacer()
                
                Button(action: onEdit) {
                    Text(pharmacy == nil ? "Add" : "Edit")
                        .font(.subheadline)
                        .fontWeight(.semibold)
                        .foregroundColor(.purple)
                }
            }
            
            if let pharmacy = pharmacy {
                VStack(alignment: .leading, spacing: 8) {
                    Text(pharmacy.pharmacyName)
                        .font(.title3)
                        .fontWeight(.semibold)
                    
                    if let address = pharmacy.address, !address.isEmpty {
                        HStack(alignment: .top) {
                            Image(systemName: "mappin.and.ellipse")
                                .foregroundColor(.secondary)
                            Text(address)
                                .font(.subheadline)
                                .foregroundColor(.secondary)
                        }
                    }
                    
                    if let phone = pharmacy.phone, !phone.isEmpty {
                        HStack {
                            Image(systemName: "phone.fill")
                                .foregroundColor(.secondary)
                            Text(phone)
                                .font(.subheadline)
                                .foregroundColor(.blue)
                        }
                    }
                    
                    if pharmacy.isMailOrder {
                        HStack {
                            Image(systemName: "shippingbox.fill")
                                .foregroundColor(.orange)
                            Text("Mail Order Pharmacy")
                                .font(.caption)
                                .foregroundColor(.orange)
                        }
                    }
                }
            } else {
                HStack {
                    Image(systemName: "plus.circle.dashed")
                        .foregroundColor(.secondary)
                    Text("No pharmacy added yet")
                        .foregroundColor(.secondary)
                }
                .padding()
            }
        }
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(16)
    }
}

// MARK: - Insurance Section

struct InsuranceSection: View {
    let insuranceList: [InsuranceRecord]
    let onAdd: () -> Void
    let onDelete: (InsuranceRecord) -> Void
    
    var body: some View {
        VStack(alignment: .leading, spacing: 15) {
            HStack {
                Image(systemName: "creditcard.fill")
                    .font(.title2)
                    .foregroundColor(.blue)
                
                Text("Insurance")
                    .font(.headline)
                
                Spacer()
                
                Button(action: onAdd) {
                    Image(systemName: "plus.circle.fill")
                        .font(.title2)
                        .foregroundColor(.purple)
                }
            }
            
            if insuranceList.isEmpty {
                HStack {
                    Image(systemName: "creditcard")
                        .foregroundColor(.secondary)
                    Text("No insurance information added")
                        .foregroundColor(.secondary)
                }
                .padding()
            } else {
                ForEach(insuranceList) { insurance in
                    InsuranceRow(insurance: insurance, onDelete: { onDelete(insurance) })
                }
            }
        }
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(16)
    }
}

struct InsuranceRow: View {
    let insurance: InsuranceRecord
    let onDelete: () -> Void
    
    var typeIcon: String {
        switch insurance.insuranceType.lowercased() {
        case "dental": return "mouth.fill"
        case "vision": return "eye.fill"
        case "pharmacy": return "pills.fill"
        default: return "heart.fill"
        }
    }
    
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Image(systemName: typeIcon)
                    .foregroundColor(.blue)
                
                VStack(alignment: .leading) {
                    Text(insurance.providerName)
                        .font(.subheadline)
                        .fontWeight(.semibold)
                    
                    if let plan = insurance.planName {
                        Text(plan)
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                }
                
                Spacer()
                
                if insurance.isPrimary {
                    Text("Primary")
                        .font(.caption2)
                        .fontWeight(.bold)
                        .padding(.horizontal, 8)
                        .padding(.vertical, 4)
                        .background(Color.green.opacity(0.2))
                        .foregroundColor(.green)
                        .cornerRadius(6)
                }
                
                Button(action: onDelete) {
                    Image(systemName: "trash")
                        .foregroundColor(.red)
                }
            }
            
            HStack(spacing: 16) {
                if let memberId = insurance.memberId {
                    VStack(alignment: .leading) {
                        Text("Member ID")
                            .font(.caption2)
                            .foregroundColor(.secondary)
                        Text(memberId)
                            .font(.caption)
                            .fontWeight(.medium)
                    }
                }
                
                if let group = insurance.groupNumber {
                    VStack(alignment: .leading) {
                        Text("Group #")
                            .font(.caption2)
                            .foregroundColor(.secondary)
                        Text(group)
                            .font(.caption)
                            .fontWeight(.medium)
                    }
                }
            }
        }
        .padding()
        .background(Color(UIColor.tertiarySystemBackground))
        .cornerRadius(12)
    }
}

// MARK: - Provider Connections Section

struct ProviderConnectionsSection: View {
    let providers: [HealthProvider]
    let onConnect: () -> Void
    let onSync: (HealthProvider) -> Void
    let onDisconnect: (HealthProvider) -> Void
    
    var body: some View {
        VStack(alignment: .leading, spacing: 15) {
            HStack {
                Image(systemName: "link.circle.fill")
                    .font(.title2)
                    .foregroundColor(.purple)
                
                VStack(alignment: .leading) {
                    Text("Connected Providers")
                        .font(.headline)
                    Text("Sync with hospitals & clinics")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
                
                Spacer()
                
                Button(action: onConnect) {
                    Image(systemName: "plus.circle.fill")
                        .font(.title2)
                        .foregroundColor(.purple)
                }
            }
            
            // Info banner
            HStack {
                Image(systemName: "info.circle.fill")
                    .foregroundColor(.blue)
                Text("Connect your healthcare providers to automatically sync your medical records")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            .padding()
            .background(Color.blue.opacity(0.1))
            .cornerRadius(10)
            
            if providers.isEmpty {
                VStack(spacing: 10) {
                    Image(systemName: "building.2")
                        .font(.largeTitle)
                        .foregroundColor(.secondary)
                    Text("No providers connected")
                        .foregroundColor(.secondary)
                    
                    Button(action: onConnect) {
                        Text("Connect a Provider")
                            .font(.subheadline)
                            .fontWeight(.semibold)
                            .foregroundColor(.white)
                            .padding(.horizontal, 20)
                            .padding(.vertical, 10)
                            .background(Color.purple)
                            .cornerRadius(20)
                    }
                }
                .frame(maxWidth: .infinity)
                .padding()
            } else {
                ForEach(providers) { provider in
                    ProviderRow(
                        provider: provider,
                        onSync: { onSync(provider) },
                        onDisconnect: { onDisconnect(provider) }
                    )
                }
            }
        }
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(16)
    }
}

struct ProviderRow: View {
    let provider: HealthProvider
    let onSync: () -> Void
    let onDisconnect: () -> Void
    
    @State private var isSyncing = false
    
    var statusColor: Color {
        switch provider.connectionStatus.lowercased() {
        case "connected": return .green
        case "pending": return .orange
        case "error": return .red
        default: return .gray
        }
    }
    
    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack {
                Image(systemName: "building.columns.fill")
                    .foregroundColor(.purple)
                
                VStack(alignment: .leading) {
                    Text(provider.providerName)
                        .font(.subheadline)
                        .fontWeight(.semibold)
                    
                    if let type = provider.providerType {
                        Text(type.capitalized)
                            .font(.caption)
                            .foregroundColor(.secondary)
                    }
                }
                
                Spacer()
                
                Circle()
                    .fill(statusColor)
                    .frame(width: 10, height: 10)
                
                Text(provider.connectionStatus.capitalized)
                    .font(.caption2)
                    .foregroundColor(statusColor)
            }
            
            HStack {
                if let lastSync = provider.lastSync {
                    Text("Last sync: \(lastSync)")
                        .font(.caption2)
                        .foregroundColor(.secondary)
                }
                
                Spacer()
                
                Button(action: {
                    isSyncing = true
                    onSync()
                    DispatchQueue.main.asyncAfter(deadline: .now() + 2) {
                        isSyncing = false
                    }
                }) {
                    if isSyncing {
                        ProgressView()
                            .scaleEffect(0.7)
                    } else {
                        Image(systemName: "arrow.triangle.2.circlepath")
                    }
                }
                .disabled(isSyncing)
                
                Button(action: onDisconnect) {
                    Image(systemName: "xmark.circle")
                        .foregroundColor(.red)
                }
            }
        }
        .padding()
        .background(Color(UIColor.tertiarySystemBackground))
        .cornerRadius(12)
    }
}

// MARK: - Sheets

struct EditPharmacySheet: View {
    @Environment(\.dismiss) var dismiss
    let pharmacy: PharmacyRecord?
    let onSave: (PharmacyRecord) -> Void
    
    @State private var pharmacyName: String = ""
    @State private var address: String = ""
    @State private var phone: String = ""
    @State private var email: String = ""
    @State private var isMailOrder: Bool = false
    @State private var isLoading = false
    
    var body: some View {
        NavigationStack {
            Form {
                Section("Pharmacy Details") {
                    TextField("Pharmacy Name", text: $pharmacyName)
                    TextField("Address", text: $address)
                    TextField("Phone", text: $phone)
                        .keyboardType(.phonePad)
                    TextField("Email", text: $email)
                        .keyboardType(.emailAddress)
                        .autocapitalization(.none)
                    
                    Toggle("Mail Order Pharmacy", isOn: $isMailOrder)
                }
            }
            .navigationTitle(pharmacy == nil ? "Add Pharmacy" : "Edit Pharmacy")
            .navigationBarTitleDisplayMode(.inline)
            .onAppear {
                if let p = pharmacy {
                    pharmacyName = p.pharmacyName
                    address = p.address ?? ""
                    phone = p.phone ?? ""
                    email = p.email ?? ""
                    isMailOrder = p.isMailOrder
                }
            }
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Save") { save() }
                        .disabled(pharmacyName.isEmpty || isLoading)
                }
            }
        }
    }
    
    private func save() {
        isLoading = true
        Task {
            do {
                let saved = try await HealthRecordsService.shared.savePharmacy(
                    pharmacyName: pharmacyName,
                    address: address.isEmpty ? nil : address,
                    phone: phone.isEmpty ? nil : phone,
                    email: email.isEmpty ? nil : email,
                    isMailOrder: isMailOrder
                )
                await MainActor.run {
                    onSave(saved)
                    dismiss()
                }
            } catch {
                isLoading = false
            }
        }
    }
}

struct AddInsuranceSheet: View {
    @Environment(\.dismiss) var dismiss
    let onSave: (InsuranceRecord) -> Void
    
    @State private var providerName = ""
    @State private var planName = ""
    @State private var memberId = ""
    @State private var groupNumber = ""
    @State private var insuranceType = "medical"
    @State private var isPrimary = true
    @State private var isLoading = false
    
    var body: some View {
        NavigationStack {
            Form {
                Section("Insurance Provider") {
                    TextField("Provider Name (e.g., Blue Cross)", text: $providerName)
                    TextField("Plan Name", text: $planName)
                    
                    Picker("Type", selection: $insuranceType) {
                        Text("Medical").tag("medical")
                        Text("Dental").tag("dental")
                        Text("Vision").tag("vision")
                        Text("Pharmacy").tag("pharmacy")
                    }
                    
                    Toggle("Primary Insurance", isOn: $isPrimary)
                }
                
                Section("Card Information") {
                    TextField("Member ID", text: $memberId)
                    TextField("Group Number", text: $groupNumber)
                }
            }
            .navigationTitle("Add Insurance")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Save") { save() }
                        .disabled(providerName.isEmpty || isLoading)
                }
            }
        }
    }
    
    private func save() {
        isLoading = true
        Task {
            do {
                let insurance = try await HealthRecordsService.shared.addInsurance(
                    providerName: providerName,
                    planName: planName.isEmpty ? nil : planName,
                    memberId: memberId.isEmpty ? nil : memberId,
                    groupNumber: groupNumber.isEmpty ? nil : groupNumber,
                    insuranceType: insuranceType,
                    isPrimary: isPrimary
                )
                await MainActor.run {
                    onSave(insurance)
                    dismiss()
                }
            } catch {
                isLoading = false
            }
        }
    }
}

struct ConnectProviderSheet: View {
    @Environment(\.dismiss) var dismiss
    let onSave: (HealthProvider) -> Void
    
    @State private var providerName = ""
    @State private var providerType = "hospital"
    @State private var isLoading = false
    
    // Popular healthcare systems for demo
    let popularProviders = [
        "Epic MyChart",
        "Cerner Health",
        "Kaiser Permanente",
        "Cleveland Clinic",
        "Mayo Clinic",
        "Stanford Health Care",
        "UCSF Health",
        "UCLA Health"
    ]
    
    var body: some View {
        NavigationStack {
            VStack {
                Form {
                    Section("Provider Information") {
                        TextField("Provider/Hospital Name", text: $providerName)
                        
                        Picker("Type", selection: $providerType) {
                            Text("Hospital").tag("hospital")
                            Text("Clinic").tag("clinic")
                            Text("Laboratory").tag("lab")
                            Text("Imaging Center").tag("imaging")
                            Text("Pharmacy").tag("pharmacy")
                        }
                    }
                    
                    Section("Popular Providers") {
                        ForEach(popularProviders, id: \.self) { provider in
                            Button(action: { providerName = provider }) {
                                HStack {
                                    Image(systemName: "building.columns")
                                        .foregroundColor(.purple)
                                    Text(provider)
                                        .foregroundColor(.primary)
                                    Spacer()
                                    if providerName == provider {
                                        Image(systemName: "checkmark.circle.fill")
                                            .foregroundColor(.green)
                                    }
                                }
                            }
                        }
                    }
                    
                    Section(footer: Text("Note: This is a demo feature. Real integration requires healthcare provider partnerships and HIPAA compliance.")) {
                        EmptyView()
                    }
                }
            }
            .navigationTitle("Connect Provider")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("Connect") { connect() }
                        .disabled(providerName.isEmpty || isLoading)
                }
            }
        }
    }
    
    private func connect() {
        isLoading = true
        Task {
            do {
                let provider = try await HealthRecordsService.shared.connectProvider(
                    providerName: providerName,
                    providerType: providerType
                )
                await MainActor.run {
                    onSave(provider)
                    dismiss()
                }
            } catch {
                isLoading = false
            }
        }
    }
}

// MARK: - Models

struct PharmacyRecord: Codable {
    let id: Int
    let pharmacyName: String
    let address: String?
    let phone: String?
    let fax: String?
    let email: String?
    let isMailOrder: Bool
    let notes: String?
    
    enum CodingKeys: String, CodingKey {
        case id, address, phone, fax, email, notes
        case pharmacyName = "pharmacy_name"
        case isMailOrder = "is_mail_order"
    }
}

struct InsuranceRecord: Identifiable, Codable {
    let id: Int
    let insuranceType: String
    let providerName: String
    let planName: String?
    let memberId: String?
    let groupNumber: String?
    let binNumber: String?
    let pcn: String?
    let phone: String?
    let isPrimary: Bool
    let effectiveDate: String?
    let expirationDate: String?
    
    enum CodingKeys: String, CodingKey {
        case id, phone, pcn
        case insuranceType = "insurance_type"
        case providerName = "provider_name"
        case planName = "plan_name"
        case memberId = "member_id"
        case groupNumber = "group_number"
        case binNumber = "bin_number"
        case isPrimary = "is_primary"
        case effectiveDate = "effective_date"
        case expirationDate = "expiration_date"
    }
}

struct HealthProvider: Identifiable, Codable {
    let id: Int
    let providerName: String
    let providerType: String?
    let connectionStatus: String
    let lastSync: String?
    let notes: String?
    
    enum CodingKeys: String, CodingKey {
        case id, notes
        case providerName = "provider_name"
        case providerType = "provider_type"
        case connectionStatus = "connection_status"
        case lastSync = "last_sync"
    }
}
