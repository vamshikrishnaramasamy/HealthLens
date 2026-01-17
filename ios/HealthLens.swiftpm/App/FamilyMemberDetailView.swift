import SwiftUI

struct FamilyMemberDetailView: View {
    let member: FamilyMember
    @State private var detail: FamilyMemberDetail?
    @State private var isLoading = true
    @State private var errorMessage: String?
    @State private var isResending = false
    @State private var resendSuccess = false
    @State private var memberConfirmed = false
    @State private var showDeleteAlert = false
    @Environment(\.dismiss) private var dismiss
    
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 25) {
                // Profile Header
                VStack(spacing: 15) {
                    ZStack {
                        Circle()
                            .fill(Color.purple.opacity(0.1))
                            .frame(width: 100, height: 100)
                        Text(String(member.name.first ?? "U"))
                            .font(.system(size: 40, weight: .bold))
                            .foregroundColor(.purple)
                    }
                    
                    VStack(spacing: 5) {
                        Text(member.name)
                            .font(.title2)
                            .fontWeight(.bold)
                        Text(member.relationship)
                            .foregroundColor(.secondary)
                    }
                }
                .frame(maxWidth: .infinity)
                .padding(.top)
                
                // Show pending confirmation if email not confirmed
                if !member.email_confirmed && !memberConfirmed {
                    PendingConfirmationView(
                        member: member,
                        isResending: $isResending,
                        resendSuccess: $resendSuccess,
                        onConfirmed: {
                            // Go back to family list to refresh
                            dismiss()
                        }
                    )
                    .padding(.horizontal)
                } else if isLoading {
                    ProgressView()
                        .frame(maxWidth: .infinity)
                        .padding(.vertical, 50)
                } else if let error = errorMessage {
                    VStack(spacing: 10) {
                        Image(systemName: "exclamationmark.triangle.fill")
                            .font(.title)
                            .foregroundColor(.orange)
                        Text(error)
                            .foregroundColor(.secondary)
                            .multilineTextAlignment(.center)
                    }
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 50)
                } else {
                    // Stats section
                    HStack(spacing: 30) {
                        StatItem(value: "\(detail?.medications.count ?? 0)", title: "Meds")
                        StatItem(value: "\(Int(detail?.adherence_rate ?? 0))%", title: "Adherence", color: (detail?.adherence_rate ?? 0) > 80 ? .green : .orange)
                    }
                    .padding()
                    .frame(maxWidth: .infinity)
                    .background(Color(UIColor.secondarySystemBackground))
                    .cornerRadius(20)
                    .shadow(color: Color.black.opacity(0.05), radius: 10, x: 0, y: 5)
                    .padding(.horizontal)
                    
                    // Today's Schedule
                    VStack(alignment: .leading, spacing: 15) {
                        Text("Today's Progress")
                            .font(.headline)
                            .padding(.horizontal)
                        
                        if let schedule = detail?.today_schedule, !schedule.isEmpty {
                            VStack(spacing: 12) {
                                ForEach(schedule) { item in
                                    MemberScheduleRow(item: item)
                                }
                            }
                            .padding(.horizontal)
                        } else {
                            Text("No doses scheduled for today")
                                .font(.caption)
                                .foregroundColor(.secondary)
                                .padding(.horizontal)
                        }
                    }
                    
                    // Medications List
                    VStack(alignment: .leading, spacing: 15) {
                        Text("Medications")
                            .font(.headline)
                            .padding(.horizontal)
                        
                        if let meds = detail?.medications, !meds.isEmpty {
                            VStack(spacing: 15) {
                                ForEach(meds) { med in
                                    MemberMedicationCard(med: med)
                                }
                            }
                            .padding(.horizontal)
                        } else {
                            Text("No active medications")
                                .font(.caption)
                                .foregroundColor(.secondary)
                                .padding(.horizontal)
                        }
                    }
                }
            }
            .padding(.bottom, 30)
        }
        .background(Color(UIColor.systemBackground))
        .navigationTitle(member.name)
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItem(placement: .navigationBarTrailing) {
                Button(action: { showDeleteAlert = true }) {
                    Image(systemName: "trash")
                        .foregroundColor(.red)
                }
            }
        }
        .alert("Remove Family Member?", isPresented: $showDeleteAlert) {
            Button("Cancel", role: .cancel) { }
            Button("Remove", role: .destructive) {
                deleteMember()
            }
        } message: {
            Text("Are you sure you want to remove \(member.name)? This action cannot be undone.")
        }
        .onAppear {
            if member.email_confirmed {
                loadDetails()
            } else {
                isLoading = false
            }
        }
    }
    
    func loadDetails() {
        isLoading = true
        errorMessage = nil
        Task {
            do {
                let result = try await APIService.shared.fetchFamilyMemberDetails(memberId: member.id)
                await MainActor.run {
                    self.detail = result
                    self.isLoading = false
                }
            } catch {
                await MainActor.run {
                    self.isLoading = false
                    self.errorMessage = error.localizedDescription
                }
            }
        }
    }
    
    func deleteMember() {
        isLoading = true
        Task {
            do {
                try await APIService.shared.deleteFamilyMember(memberId: member.id)
                await MainActor.run {
                    dismiss()
                }
            } catch {
                await MainActor.run {
                    self.isLoading = false
                    self.errorMessage = error.localizedDescription
                }
            }
        }
    }
}

struct PendingConfirmationView: View {
    let member: FamilyMember
    @Binding var isResending: Bool
    @Binding var resendSuccess: Bool
    var onConfirmed: (() -> Void)?
    @State private var isConfirming = false
    
    var body: some View {
        VStack(spacing: 20) {
            Image(systemName: "envelope.badge.fill")
                .font(.system(size: 50))
                .foregroundColor(.orange)
            
            Text("Awaiting Confirmation")
                .font(.title3)
                .fontWeight(.bold)
            
            Text("We've sent an email to \(member.email). They need to click the confirmation link before you can view their health data.")
                .font(.subheadline)
                .foregroundColor(.secondary)
                .multilineTextAlignment(.center)
                .padding(.horizontal)
            
            if resendSuccess {
                HStack {
                    Image(systemName: "checkmark.circle.fill")
                        .foregroundColor(.green)
                    Text("Email sent!")
                        .foregroundColor(.green)
                }
                .padding(.vertical, 10)
            } else {
                VStack(spacing: 12) {
                    Button(action: resendEmail) {
                        if isResending {
                            ProgressView()
                                .progressViewStyle(CircularProgressViewStyle(tint: .white))
                        } else {
                            Text("Resend Confirmation Email")
                        }
                    }
                    .frame(maxWidth: .infinity)
                    .frame(height: 50)
                    .background(Color.purple)
                    .foregroundColor(.white)
                    .cornerRadius(12)
                    .disabled(isResending || isConfirming)
                    
                    // Dev bypass button
                    Button(action: manualConfirm) {
                        if isConfirming {
                            ProgressView()
                                .progressViewStyle(CircularProgressViewStyle(tint: .purple))
                        } else {
                            Text("🔧 Confirm Manually (Dev)")
                        }
                    }
                    .frame(maxWidth: .infinity)
                    .frame(height: 44)
                    .background(Color.gray.opacity(0.1))
                    .foregroundColor(.purple)
                    .cornerRadius(12)
                    .disabled(isResending || isConfirming)
                }
            }
        }
        .padding(25)
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(20)
        .shadow(color: Color.black.opacity(0.05), radius: 10, x: 0, y: 5)
    }
    
    func resendEmail() {
        isResending = true
        Task {
            do {
                try await APIService.shared.resendConfirmationEmail(memberId: member.id)
                await MainActor.run {
                    isResending = false
                    resendSuccess = true
                }
            } catch {
                await MainActor.run {
                    isResending = false
                    print("Error resending email: \(error)")
                }
            }
        }
    }
    
    func manualConfirm() {
        isConfirming = true
        Task {
            do {
                try await APIService.shared.manuallyConfirmMember(memberId: member.id)
                await MainActor.run {
                    isConfirming = false
                    onConfirmed?()
                }
            } catch {
                await MainActor.run {
                    isConfirming = false
                    print("Error confirming: \(error)")
                }
            }
        }
    }
}

struct StatItem: View {
    let value: String
    let title: String
    var color: Color = .primary
    
    var body: some View {
        VStack(spacing: 4) {
            Text(value)
                .font(.title3)
                .fontWeight(.bold)
                .foregroundColor(color)
            Text(title)
                .font(.caption2)
                .foregroundColor(.secondary)
                .textCase(.uppercase)
        }
    }
}

struct MemberScheduleRow: View {
    let item: FamilyMemberScheduleItem
    
    var body: some View {
        HStack(spacing: 15) {
            Circle()
                .fill(item.status == "taken" ? Color.green : Color.orange.opacity(0.2))
                .frame(width: 10, height: 10)
            
            VStack(alignment: .leading, spacing: 2) {
                Text(item.medication)
                    .font(.subheadline)
                    .fontWeight(.medium)
                Text("\(item.dosage) • \(item.scheduled_time)")
                    .font(.caption)
                    .foregroundColor(.secondary)
            }
            
            Spacer()
            
            if item.status == "taken" {
                Image(systemName: "checkmark.circle.fill")
                    .foregroundColor(.green)
            } else {
                Text("Pending")
                    .font(.caption2)
                    .padding(.horizontal, 8)
                    .padding(.vertical, 4)
                    .background(Color.orange.opacity(0.1))
                    .foregroundColor(.orange)
                    .cornerRadius(8)
            }
        }
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(15)
    }
}

struct MemberMedicationCard: View {
    let med: FamilyMemberMedication
    
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                VStack(alignment: .leading, spacing: 4) {
                    Text(med.name)
                        .font(.headline)
                    Text(med.dosage)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                }
                Spacer()
                ZStack {
                    Circle()
                        .stroke(Color.gray.opacity(0.1), lineWidth: 4)
                        .frame(width: 44, height: 44)
                    Circle()
                        .trim(from: 0, to: CGFloat(med.completion_rate / 100))
                        .stroke(Color.purple, style: StrokeStyle(lineWidth: 4, lineCap: .round))
                        .frame(width: 44, height: 44)
                        .rotationEffect(.degrees(-90))
                    Text("\(Int(med.completion_rate))%")
                        .font(.system(size: 10, weight: .bold))
                }
            }
            
            HStack {
                Label(med.frequency, systemImage: "clock")
                    .font(.caption)
                    .foregroundColor(.secondary)
                Spacer()
                Text("\(med.taken_today)/\(med.total_today) today")
                    .font(.caption)
                    .fontWeight(.bold)
                    .foregroundColor(.purple)
            }
        }
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(15)
    }
}
