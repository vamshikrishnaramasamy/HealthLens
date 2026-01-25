import Foundation
import UIKit

class APIService {
    static let shared = APIService()
    
    // Use the centralized API configuration from AppSettings
    private var baseURL: String {
        return "\(AppSettings.apiBaseURL)/api"
    }
    
    var token: String? = nil
    
    func login(email: String, password: [Character]) async throws -> (String, UserProfile) {
        let url = URL(string: "\(baseURL)/auth/login")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let body = ["email": email, "password": String(password)]
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        do {
            let (data, response) = try await URLSession.shared.data(for: request)
            
            guard let httpResponse = response as? HTTPURLResponse else {
                throw APIError.invalidResponse
            }
            
            if httpResponse.statusCode == 200 {
                let result = try JSONDecoder().decode(LoginResponse.self, from: data)
                return (result.token, result.user)
            } else {
                let error = try? JSONDecoder().decode(ErrorResponse.self, from: data)
                throw APIError.serverError(error?.error ?? "Status: \(httpResponse.statusCode)")
            }
        } catch {
            print("Login Error: \(error)")
            throw APIError.serverError("Network: \(error.localizedDescription)")
        }
    }
    
    func register(name: String, email: String, password: [Character]) async throws -> (String, UserProfile) {
        let url = URL(string: "\(baseURL)/auth/register")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let body = ["name": name, "email": email, "password": String(password)]
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        do {
            let (data, response) = try await URLSession.shared.data(for: request)
            
            guard let httpResponse = response as? HTTPURLResponse else {
                throw APIError.invalidResponse
            }
            
            if httpResponse.statusCode == 201 || httpResponse.statusCode == 200 {
                let result = try JSONDecoder().decode(LoginResponse.self, from: data)
                return (result.token, result.user)
            } else {
                let error = try? JSONDecoder().decode(ErrorResponse.self, from: data)
                throw APIError.serverError(error?.error ?? "Status: \(httpResponse.statusCode)")
            }
        } catch {
            print("Registration Error: \(error)")
            throw APIError.serverError("Network: \(error.localizedDescription)")
        }
    }
    
    func signInWithGoogle() async throws -> (String, UserProfile) {
        let url = URL(string: "\(baseURL)/auth/google")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        
        // In a real implementation, you would get the Google ID token from the Google Sign-In SDK
        // For now, this triggers a demo/mock Google sign-in flow on the backend
        let body: [String: String] = ["platform": "ios"]
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        do {
            let (data, response) = try await URLSession.shared.data(for: request)
            
            guard let httpResponse = response as? HTTPURLResponse else {
                throw APIError.invalidResponse
            }
            
            if httpResponse.statusCode == 200 || httpResponse.statusCode == 201 {
                let result = try JSONDecoder().decode(LoginResponse.self, from: data)
                return (result.token, result.user)
            } else {
                let error = try? JSONDecoder().decode(ErrorResponse.self, from: data)
                throw APIError.serverError(error?.error ?? "Google Sign-In failed")
            }
        } catch {
            print("Google Sign-In Error: \(error)")
            throw APIError.serverError("Google Sign-In: \(error.localizedDescription)")
        }
    }
    
    func exchangeGoogleCode(code: String, redirectURI: String) async throws -> (String, UserProfile) {
        let url = URL(string: "\(baseURL)/auth/google/callback")!
        
        let body: [String: String] = [
            "code": code,
            "redirect_uri": redirectURI
        ]
        let bodyData = try JSONSerialization.data(withJSONObject: body)
        
        // Retry logic for transient network failures
        let maxRetries = 3
        var lastError: Error?
        
        for attempt in 1...maxRetries {
            do {
                var request = URLRequest(url: url)
                request.httpMethod = "POST"
                request.addValue("application/json", forHTTPHeaderField: "Content-Type")
                request.httpBody = bodyData
                request.timeoutInterval = 30 // 30 second timeout
                
                let (data, response) = try await URLSession.shared.data(for: request)
                
                guard let httpResponse = response as? HTTPURLResponse else {
                    throw APIError.invalidResponse
                }
                
                if httpResponse.statusCode == 200 || httpResponse.statusCode == 201 {
                    let result = try JSONDecoder().decode(LoginResponse.self, from: data)
                    return (result.token, result.user)
                } else {
                    let error = try? JSONDecoder().decode(ErrorResponse.self, from: data)
                    throw APIError.serverError(error?.error ?? "Token exchange failed")
                }
            } catch let error as APIError {
                // Don't retry API errors (server responded with error)
                throw error
            } catch {
                print("Google Token Exchange Error (attempt \(attempt)/\(maxRetries)): \(error)")
                lastError = error
                
                // Wait before retrying (except on last attempt)
                if attempt < maxRetries {
                    try await Task.sleep(nanoseconds: 1_000_000_000) // 1 second
                }
            }
        }
        
        // All retries exhausted
        throw APIError.serverError("Connection failed. Please check your internet connection and try again.")
    }
    
    func fetchMedications() async throws -> [Medication] {
        let url = URL(string: "\(baseURL)/medications")!
        var request = URLRequest(url: url)
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        
        if httpResponse.statusCode == 200 {
            let response = try JSONDecoder().decode(MedicationResponse.self, from: data)
            return response.medications
        } else {
            throw APIError.serverError("Failed to fetch medications: \(httpResponse.statusCode)")
        }
    }
    
    func fetchStats() async throws -> AdherenceStats {
        let url = URL(string: "\(baseURL)/stats/adherence")!
        var request = URLRequest(url: url)
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        
        if httpResponse.statusCode == 200 {
            return try JSONDecoder().decode(AdherenceStats.self, from: data)
        } else {
            throw APIError.serverError("Failed to fetch stats")
        }
    }
    
    func takeDose(medicationId: Int, doseTime: String) async throws {
        let url = URL(string: "\(baseURL)/medications/dose-taken")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let now = Date()
        let isoFormatter = ISO8601DateFormatter()
        let takenAt = isoFormatter.string(from: now)
        
        let body: [String: Any] = [
            "medication_id": medicationId,
            "dose_time": doseTime,
            "taken_at": takenAt
        ]
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (_, response) = try await URLSession.shared.data(for: request)
        guard let httpResponse = response as? HTTPURLResponse, (200...299).contains(httpResponse.statusCode) else {
            throw APIError.serverError("Failed to record dose")
        }
    }
    
    func fetchDosesToday() async throws -> [String: DoseGroup] {
        let url = URL(string: "\(baseURL)/medications/doses-today")!
        var request = URLRequest(url: url)
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        
        if httpResponse.statusCode == 200 {
            let result = try JSONDecoder().decode(DailyDosesResponse.self, from: data)
            return result.medications
        } else {
            throw APIError.serverError("Failed to fetch daily doses")
        }
    }
    
    func scanPill(image: UIImage) async throws -> Medication {
        let url = URL(string: "\(baseURL)/scan/pill")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        guard let imageData = image.jpegData(compressionQuality: 0.8) else {
            throw APIError.serverError("Could not process image")
        }
        
        let base64Image = imageData.base64EncodedString()
        let body = ["image": "data:image/jpeg;base64,\(base64Image)"]
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        
        if httpResponse.statusCode == 200 {
            let result = try JSONDecoder().decode(ScanResponse.self, from: data)
            return Medication(
                id: Int.random(in: 1000...9999),
                name: result.pill.name,
                dosage: result.pill.dosage,
                frequency: "As Needed",
                time_slots: "[\"08:00\"]",
                instructions: result.pill.description ?? result.pill.side_effects
            )
        } else {
            throw APIError.serverError("Scan failed: \(httpResponse.statusCode)")
        }
    }
    
    func scanFood(image: UIImage) async throws -> FoodNutrition {
        let url = URL(string: "\(baseURL)/scan/food")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        guard let imageData = image.jpegData(compressionQuality: 0.8) else {
            throw APIError.serverError("Could not process image")
        }
        
        let base64Image = imageData.base64EncodedString()
        let body = ["image": "data:image/jpeg;base64,\(base64Image)"]
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        
        if httpResponse.statusCode == 200 {
            let result = try JSONDecoder().decode(FoodScanResponse.self, from: data)
            return result.food
        } else {
            let error = try? JSONDecoder().decode(ErrorResponse.self, from: data)
            throw APIError.serverError(error?.error ?? "Food scan failed: \(httpResponse.statusCode)")
        }
    }
    
    func addMedication(name: String, dosage: String, frequency: String, time_slots: String, instructions: String?) async throws {
        let url = URL(string: "\(baseURL)/medications")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let body: [String: Any] = [
            "name": name,
            "dosage": dosage,
            "frequency": frequency,
            "time_slots": time_slots,
            "instructions": instructions ?? ""
        ]
        
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (_, response) = try await URLSession.shared.data(for: request)
        guard let httpResponse = response as? HTTPURLResponse, (200...299).contains(httpResponse.statusCode) else {
            throw APIError.serverError("Failed to add medication")
        }
    }
    
    func fetchFamilyMembers() async throws -> [FamilyMember] {
        let url = URL(string: "\(baseURL)/family/members")!
        var request = URLRequest(url: url)
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        
        if httpResponse.statusCode == 200 {
            let result = try JSONDecoder().decode(FamilyMemberListResponse.self, from: data)
            return result.family_members
        } else {
            throw APIError.serverError("Failed to fetch family members: \(httpResponse.statusCode)")
        }
    }
    
    func addFamilyMember(name: String, email: String, relationship: String, accessCode: String?) async throws {
        let url = URL(string: "\(baseURL)/family/members")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        var body: [String: String] = [
            "name": name,
            "email": email,
            "relationship": relationship
        ]
        
        if let accessCode = accessCode, !accessCode.isEmpty {
            body["access_code"] = accessCode
        }
        
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        
        if !(200...299).contains(httpResponse.statusCode) {
            let error = try? JSONDecoder().decode(ErrorResponse.self, from: data)
            throw APIError.serverError(error?.error ?? "Status: \(httpResponse.statusCode)")
        }
    }
    
    func fetchFamilyMemberDetails(memberId: Int) async throws -> FamilyMemberDetail {
        let url = URL(string: "\(baseURL)/family/members/\(memberId)")!
        var request = URLRequest(url: url)
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        
        if httpResponse.statusCode == 200 {
            return try JSONDecoder().decode(FamilyMemberDetail.self, from: data)
        } else {
            throw APIError.serverError("Failed to fetch member details: \(httpResponse.statusCode)")
        }
    }
    
    func generateAccessCode() async throws -> String {
        let url = URL(string: "\(baseURL)/auth/generate-access-code")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        
        if httpResponse.statusCode == 200 {
            let result = try JSONDecoder().decode(AccessCodeResponse.self, from: data)
            return result.access_code
        } else {
            throw APIError.serverError("Failed to generate access code")
        }
    }
    
    func resendConfirmationEmail(memberId: Int) async throws {
        let url = URL(string: "\(baseURL)/family/members/\(memberId)/resend-confirmation")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (_, response) = try await URLSession.shared.data(for: request)
        guard let httpResponse = response as? HTTPURLResponse, (200...299).contains(httpResponse.statusCode) else {
            throw APIError.serverError("Failed to resend confirmation email")
        }
    }
    
    func manuallyConfirmMember(memberId: Int) async throws {
        let url = URL(string: "\(baseURL)/family/members/\(memberId)/confirm")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (_, response) = try await URLSession.shared.data(for: request)
        guard let httpResponse = response as? HTTPURLResponse, (200...299).contains(httpResponse.statusCode) else {
            throw APIError.serverError("Failed to confirm member")
        }
    }
    
    func fetchEmergencyContacts() async throws -> [EmergencyContact] {
        let url = URL(string: "\(baseURL)/emergency/contacts")!
        var request = URLRequest(url: url)
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse, httpResponse.statusCode == 200 else {
            throw APIError.serverError("Failed to fetch contacts")
        }
        
        let result = try JSONDecoder().decode(EmergencyContactsResponse.self, from: data)
        return result.contacts
    }
    
    func addEmergencyContact(name: String, email: String?, phone: String?, relationship: String?, source: String) async throws {
        let url = URL(string: "\(baseURL)/emergency/contacts")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.addValue("application/json", forHTTPHeaderField: "Content-Type")
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let body: [String: Any] = [
            "name": name,
            "email": email ?? "",
            "phone": phone ?? "",
            "relationship": relationship ?? "",
            "source": source
        ]
        
        request.httpBody = try JSONSerialization.data(withJSONObject: body)
        
        let (_, response) = try await URLSession.shared.data(for: request)
        guard let httpResponse = response as? HTTPURLResponse, (200...299).contains(httpResponse.statusCode) else {
            throw APIError.serverError("Failed to add contact")
        }
    }
    
    func deleteEmergencyContact(contactId: Int) async throws {
        let url = URL(string: "\(baseURL)/emergency/contacts/\(contactId)")!
        var request = URLRequest(url: url)
        request.httpMethod = "DELETE"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (_, response) = try await URLSession.shared.data(for: request)
        guard let httpResponse = response as? HTTPURLResponse, (200...299).contains(httpResponse.statusCode) else {
            throw APIError.serverError("Failed to delete contact")
        }
    }

    func deleteFamilyMember(memberId: Int) async throws {
        let url = URL(string: "\(baseURL)/family/members/\(memberId)")!
        var request = URLRequest(url: url)
        request.httpMethod = "DELETE"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (_, response) = try await URLSession.shared.data(for: request)
        guard let httpResponse = response as? HTTPURLResponse, (200...299).contains(httpResponse.statusCode) else {
            throw APIError.serverError("Failed to delete member")
        }
    }
    
    func deleteMedication(medicationId: Int) async throws {
        let url = URL(string: "\(baseURL)/medications/\(medicationId)")!
        var request = URLRequest(url: url)
        request.httpMethod = "DELETE"
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (_, response) = try await URLSession.shared.data(for: request)
        guard let httpResponse = response as? HTTPURLResponse, (200...299).contains(httpResponse.statusCode) else {
            throw APIError.serverError("Failed to delete medication")
        }
    }
    
    func fetchProfile() async throws -> UserProfile {
        let url = URL(string: "\(baseURL)/auth/profile")!
        var request = URLRequest(url: url)
        if let token = token {
            request.addValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }
        
        if httpResponse.statusCode == 200 {
            return try JSONDecoder().decode(UserProfile.self, from: data)
        } else {
            throw APIError.serverError("Failed to fetch profile")
        }
    }
}

struct AccessCodeResponse: Codable {
    let access_code: String
}

enum APIError: Error, LocalizedError {
    case invalidResponse
    case serverError(String)
    
    var errorDescription: String? {
        switch self {
        case .invalidResponse: return "Invalid response from server"
        case .serverError(let msg): return msg
        }
    }
    
    var detailedDescription: String {
        switch self {
        case .invalidResponse: return "Invalid response"
        case .serverError(let msg): return "Server Error: \(msg)"
        }
    }
}

struct LoginResponse: Codable {
    let token: String
    let user: UserProfile
}

struct ErrorResponse: Codable {
    let error: String
}

struct MedicationResponse: Codable {
    let medications: [Medication]
}

struct ScanResponse: Codable {
    let pill: PillInfo
    let interactions: [String]?
}

struct PillInfo: Codable {
    let name: String
    let dosage: String
    let category: String?
    let description: String?
    let side_effects: String?
    let warnings: String?
}

struct FamilyMemberListResponse: Codable {
    let family_members: [FamilyMember]
}

struct DailyDosesResponse: Codable {
    let date: String
    let medications: [String: DoseGroup]
}

struct DoseGroup: Codable {
    let medication_id: Int
    let name: String
    let daily_doses: Int
    let doses_taken: Int
    let dose_status: [DoseStatus]
}

struct DoseStatus: Codable {
    let dose_number: Int
    let scheduled_time: String
    let taken: Bool
    let taken_at: String?
}

// Family Member Details
struct FamilyMemberDetail: Codable {
    let id: Int
    let name: String
    let email: String
    let relationship: String
    let adherence_rate: Double
    let medications: [FamilyMemberMedication]
    let today_schedule: [FamilyMemberScheduleItem]
}

struct FamilyMemberMedication: Codable, Identifiable {
    let id: Int
    let name: String
    let dosage: String
    let frequency: String
    let time_slots: [String]
    let instructions: String?
    let taken_today: Int
    let total_today: Int
    let completion_rate: Double
}

struct FamilyMemberScheduleItem: Codable, Identifiable {
    var id: Int { log_id }
    let log_id: Int
    let medication: String
    let dosage: String
    let scheduled_time: String
    let status: String
}
