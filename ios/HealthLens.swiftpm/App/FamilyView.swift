import SwiftUI



struct FamilyView: View {
    @State private var members: [FamilyMember] = []
    @State private var isLoading = true
    @State private var showingAddMember = false
    
    var familyAdherence: Int {
        let activeMembers = members.filter { $0.adherence_rate > 0 }
        if activeMembers.isEmpty { return 0 }
        let total = activeMembers.map { $0.adherence_rate }.reduce(0, +)
        return Int(total / Double(activeMembers.count))
    }
    
    var body: some View {
        NavigationView {
            ScrollView {
                VStack(alignment: .leading, spacing: 25) {
                    // Header
                    VStack(alignment: .leading, spacing: 5) {
                        Text("Family Care")
                            .font(.system(size: 34, weight: .bold, design: .rounded))
                        Text("Monitor medication for your loved ones")
                            .font(.subheadline)
                            .foregroundColor(.secondary)
                    }
                    .padding(.horizontal)
                    
                    // Adherence Summary
                    HStack {
                        VStack(alignment: .leading) {
                            Text("Family Adherence")
                                .font(.headline)
                            Text("Overall average")
                                .font(.caption)
                                .foregroundColor(.secondary)
                        }
                        Spacer()
                        Text("\(familyAdherence)%")
                            .font(.title)
                            .fontWeight(.bold)
                            .foregroundColor(familyAdherence > 80 ? .green : (familyAdherence > 50 ? .orange : .red))
                    }
                    .padding()
                    .background(Color(UIColor.secondarySystemBackground))
                    .cornerRadius(20)
                    .shadow(color: Color.black.opacity(0.05), radius: 10, x: 0, y: 5)
                    .padding(.horizontal)
                    
                    // Members List
                    VStack(alignment: .leading, spacing: 15) {
                        HStack {
                            Text("Members")
                                .font(.title2)
                                .fontWeight(.bold)
                            Spacer()
                            Button(action: { showingAddMember = true }) {
                                Image(systemName: "plus.circle.fill")
                                    .font(.title2)
                                    .foregroundColor(.purple)
                            }
                        }
                        .padding(.horizontal)
                        
                        if members.isEmpty && !isLoading {
                            VStack(spacing: 15) {
                                Image(systemName: "person.2.badge.plus")
                                    .font(.system(size: 50))
                                    .foregroundColor(.gray.opacity(0.3))
                                Text("No family members added")
                                    .foregroundColor(.secondary)
                            }
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 30)
                        } else {
                            ForEach(members) { member in
                                NavigationLink(destination: FamilyMemberDetailView(member: member)) {
                                    FamilyMemberCard(member: member)
                                }
                                .buttonStyle(PlainButtonStyle())
                            }
                            .padding(.horizontal)
                        }
                    }
                }
                .padding(.vertical)
            }
            .background(Color(UIColor.systemBackground))
            .navigationBarHidden(true)
            .onAppear {
                loadMembers()
            }
            .refreshable {
                loadMembers()
            }
            .sheet(isPresented: $showingAddMember) {
                AddFamilyMemberView()
                    .onDisappear {
                        loadMembers()
                    }
            }
        }
    }
    
    func loadMembers() {
        isLoading = true
        Task {
            do {
                let members = try await APIService.shared.fetchFamilyMembers()
                await MainActor.run {
                    self.members = members
                    self.isLoading = false
                }
            } catch {
                await MainActor.run {
                    self.isLoading = false
                    print("Error loading family members: \(error)")
                }
            }
        }
    }
}

struct FamilyMemberCard: View {
    let member: FamilyMember
    
    var body: some View {
        HStack(spacing: 15) {
            ZStack {
                Circle()
                    .fill(Color.purple.opacity(0.1))
                    .frame(width: 50, height: 50)
                Text(String(member.name.first ?? "U"))
                    .font(.headline)
                    .foregroundColor(.purple)
            }
            
            VStack(alignment: .leading, spacing: 4) {
                Text(member.name)
                    .font(.headline)
                HStack(spacing: 6) {
                    Text(member.relationship)
                        .font(.subheadline)
                        .foregroundColor(.secondary)
                    if !member.email_confirmed {
                        Text("• Pending")
                            .font(.caption2)
                            .foregroundColor(.orange)
                    }
                }
            }
            
            Spacer()
            
            if member.email_confirmed {
                VStack(alignment: .trailing) {
                    Text("\(Int(member.adherence_rate))%")
                        .font(.headline)
                        .foregroundColor(member.adherence_rate > 90 ? .green : (member.adherence_rate > 70 ? .orange : .red))
                    Text("Adherence")
                        .font(.caption2)
                        .foregroundColor(.secondary)
                }
            } else {
                Image(systemName: "envelope.badge")
                    .foregroundColor(.orange)
                    .font(.title3)
            }
        }
        .padding()
        .background(Color(UIColor.secondarySystemBackground))
        .cornerRadius(20)
        .shadow(color: Color.black.opacity(0.05), radius: 10, x: 0, y: 5)
    }
}
