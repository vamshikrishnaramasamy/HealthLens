import Foundation

struct UserProfile: Codable {
    let id: Int
    let name: String
    let email: String
    var access_code: String?
}

struct Medication: Codable, Identifiable {
    let id: Int
    let name: String
    let dosage: String
    let frequency: String
    let time_slots: String // JSON string like ["08:00"]
    let instructions: String?
    
    var times: [String] {
        guard let data = time_slots.data(using: .utf8) else { return [] }
        return (try? JSONDecoder().decode([String].self, from: data)) ?? []
    }
}

struct AdherenceStats: Codable {
    let adherence_rate: Double
    let current_streak: Int
    let total_doses: Int
    let taken_doses: Int
}

struct FamilyMember: Codable, Identifiable {
    let id: Int
    let name: String
    let email: String
    let relationship: String
    let adherence_rate: Double
    let connection_completed: Bool
    let email_confirmed: Bool
}

struct EmergencyContact: Codable, Identifiable {
    let id: Int
    let name: String
    let email: String?
    let phone: String?
    let relationship: String?
    let source: String
}

struct EmergencyContactsResponse: Codable {
    let contacts: [EmergencyContact]
}
