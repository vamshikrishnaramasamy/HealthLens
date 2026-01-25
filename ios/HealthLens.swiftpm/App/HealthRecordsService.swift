import Foundation

/// Service for managing health records API calls
class HealthRecordsService {
    static let shared = HealthRecordsService()
    
    private var baseURL: String {
        return "\(AppSettings.apiBaseURL)/api/health"
    }
    
    private var token: String? {
        return APIService.shared.token
    }
    
    // MARK: - Summary
    
    func fetchSummary() async throws -> HealthSummary {
        let url = URL(string: "\(baseURL)/summary")!
        var request = URLRequest(url: url)
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct SummaryResponse: Codable {
            let conditions: [MedicalCondition]
            let allergies: [AllergyRecord]
            let surgeries: [SurgeryRecord]
            let immunizations: [ImmunizationRecord]
        }
        
        let response = try JSONDecoder().decode(SummaryResponse.self, from: data)
        return HealthSummary(
            conditions: response.conditions,
            allergies: response.allergies,
            surgeries: response.surgeries,
            immunizations: response.immunizations
        )
    }
    
    // MARK: - Conditions
    
    func addCondition(name: String, status: String, diagnosisDate: Date, notes: String?) async throws -> MedicalCondition {
        let url = URL(string: "\(baseURL)/conditions")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd"
        
        var body: [String: Any] = [
            "name": name,
            "status": status,
            "diagnosis_date": formatter.string(from: diagnosisDate)
        ]
        if let notes = notes { body["notes"] = notes }
        
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct Response: Codable {
            let condition: MedicalCondition
        }
        return try JSONDecoder().decode(Response.self, from: data).condition
    }
    
    func deleteCondition(id: Int) async throws {
        let url = URL(string: "\(baseURL)/conditions/\(id)")!
        var request = URLRequest(url: url)
        request.httpMethod = "DELETE"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        _ = try await URLSession.shared.data(for: request)
    }
    
    // MARK: - Allergies
    
    func addAllergy(allergen: String, reaction: String?, severity: String, notes: String?) async throws -> AllergyRecord {
        let url = URL(string: "\(baseURL)/allergies")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        var body: [String: Any] = [
            "allergen": allergen,
            "severity": severity
        ]
        if let reaction = reaction { body["reaction"] = reaction }
        if let notes = notes { body["notes"] = notes }
        
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct Response: Codable {
            let allergy: AllergyRecord
        }
        return try JSONDecoder().decode(Response.self, from: data).allergy
    }
    
    func deleteAllergy(id: Int) async throws {
        let url = URL(string: "\(baseURL)/allergies/\(id)")!
        var request = URLRequest(url: url)
        request.httpMethod = "DELETE"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        _ = try await URLSession.shared.data(for: request)
    }
    
    // MARK: - Surgeries
    
    func addSurgery(procedureName: String, surgeryDate: Date, hospital: String?, surgeon: String?, notes: String?) async throws -> SurgeryRecord {
        let url = URL(string: "\(baseURL)/surgeries")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd"
        
        var body: [String: Any] = [
            "procedure_name": procedureName,
            "surgery_date": formatter.string(from: surgeryDate)
        ]
        if let hospital = hospital { body["hospital"] = hospital }
        if let surgeon = surgeon { body["surgeon"] = surgeon }
        if let notes = notes { body["notes"] = notes }
        
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct Response: Codable {
            let surgery: SurgeryRecord
        }
        return try JSONDecoder().decode(Response.self, from: data).surgery
    }
    
    func deleteSurgery(id: Int) async throws {
        let url = URL(string: "\(baseURL)/surgeries/\(id)")!
        var request = URLRequest(url: url)
        request.httpMethod = "DELETE"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        _ = try await URLSession.shared.data(for: request)
    }
    
    // MARK: - Immunizations
    
    func addImmunization(vaccineName: String, dateAdministered: Date, provider: String?, lotNumber: String?, notes: String?) async throws -> ImmunizationRecord {
        let url = URL(string: "\(baseURL)/immunizations")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd"
        
        var body: [String: Any] = [
            "vaccine_name": vaccineName,
            "date_administered": formatter.string(from: dateAdministered)
        ]
        if let provider = provider { body["provider"] = provider }
        if let lotNumber = lotNumber { body["lot_number"] = lotNumber }
        if let notes = notes { body["notes"] = notes }
        
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct Response: Codable {
            let immunization: ImmunizationRecord
        }
        return try JSONDecoder().decode(Response.self, from: data).immunization
    }
    
    func deleteImmunization(id: Int) async throws {
        let url = URL(string: "\(baseURL)/immunizations/\(id)")!
        var request = URLRequest(url: url)
        request.httpMethod = "DELETE"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        _ = try await URLSession.shared.data(for: request)
    }
    
    // MARK: - Pharmacy
    
    func fetchPharmacy() async throws -> PharmacyRecord? {
        let url = URL(string: "\(baseURL)/pharmacy")!
        var request = URLRequest(url: url)
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct Response: Codable {
            let pharmacy: PharmacyRecord?
        }
        return try JSONDecoder().decode(Response.self, from: data).pharmacy
    }
    
    func savePharmacy(pharmacyName: String, address: String?, phone: String?, email: String?, isMailOrder: Bool) async throws -> PharmacyRecord {
        let url = URL(string: "\(baseURL)/pharmacy")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        var body: [String: Any] = [
            "pharmacy_name": pharmacyName,
            "is_mail_order": isMailOrder
        ]
        if let address = address { body["address"] = address }
        if let phone = phone { body["phone"] = phone }
        if let email = email { body["email"] = email }
        
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct Response: Codable {
            let pharmacy: PharmacyRecord
        }
        return try JSONDecoder().decode(Response.self, from: data).pharmacy
    }
    
    // MARK: - Insurance
    
    func fetchInsurance() async throws -> [InsuranceRecord] {
        let url = URL(string: "\(baseURL)/insurance")!
        var request = URLRequest(url: url)
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct Response: Codable {
            let insurance: [InsuranceRecord]
        }
        return try JSONDecoder().decode(Response.self, from: data).insurance
    }
    
    func addInsurance(providerName: String, planName: String?, memberId: String?, groupNumber: String?, insuranceType: String, isPrimary: Bool) async throws -> InsuranceRecord {
        let url = URL(string: "\(baseURL)/insurance")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        var body: [String: Any] = [
            "provider_name": providerName,
            "insurance_type": insuranceType,
            "is_primary": isPrimary
        ]
        if let planName = planName { body["plan_name"] = planName }
        if let memberId = memberId { body["member_id"] = memberId }
        if let groupNumber = groupNumber { body["group_number"] = groupNumber }
        
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct Response: Codable {
            let insurance: InsuranceRecord
        }
        return try JSONDecoder().decode(Response.self, from: data).insurance
    }
    
    func deleteInsurance(id: Int) async throws {
        let url = URL(string: "\(baseURL)/insurance/\(id)")!
        var request = URLRequest(url: url)
        request.httpMethod = "DELETE"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        _ = try await URLSession.shared.data(for: request)
    }
    
    // MARK: - Health Providers
    
    func fetchProviders() async throws -> [HealthProvider] {
        let url = URL(string: "\(baseURL)/providers")!
        var request = URLRequest(url: url)
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct Response: Codable {
            let providers: [HealthProvider]
        }
        return try JSONDecoder().decode(Response.self, from: data).providers
    }
    
    func connectProvider(providerName: String, providerType: String) async throws -> HealthProvider {
        let url = URL(string: "\(baseURL)/providers")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let body: [String: Any] = [
            "provider_name": providerName,
            "provider_type": providerType
        ]
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct Response: Codable {
            let provider: HealthProvider
        }
        return try JSONDecoder().decode(Response.self, from: data).provider
    }
    
    func syncProvider(id: Int) async throws -> HealthProvider {
        let url = URL(string: "\(baseURL)/providers/\(id)/sync")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, _) = try await URLSession.shared.data(for: request)
        
        struct Response: Codable {
            let provider: HealthProvider
        }
        return try JSONDecoder().decode(Response.self, from: data).provider
    }
    
    func disconnectProvider(id: Int) async throws {
        let url = URL(string: "\(baseURL)/providers/\(id)")!
        var request = URLRequest(url: url)
        request.httpMethod = "DELETE"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        _ = try await URLSession.shared.data(for: request)
    }
}
