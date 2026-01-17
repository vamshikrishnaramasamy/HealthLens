import SwiftUI

enum AddMemberField: Hashable {
    case name, email, accessCode
}

struct AddFamilyMemberView: View {
    @Environment(\.dismiss) var dismiss
    @State private var name = ""
    @State private var email = ""
    @State private var relationship = "Parent"
    @State private var accessCode = ""
    @State private var isLoading = false
    @State private var errorMessage: String? = nil
    @FocusState private var focusedField: AddMemberField?
    
    let relationships = ["Parent", "Spouse", "Child", "Grandparent", "Sibling", "Other"]
    
    var body: some View {
        NavigationView {
            Form {
                Section(header: Text("Identify Member")) {
                    TextField("Full Name", text: $name)
                        .focused($focusedField, equals: .name)
                        .submitLabel(.next)
                        .onSubmit { focusedField = .email }
                    TextField("Email Address", text: $email)
                        .keyboardType(.emailAddress)
                        .autocapitalization(.none)
                        .focused($focusedField, equals: .email)
                        .submitLabel(.next)
                        .onSubmit { focusedField = .accessCode }
                    
                    Picker("Relationship", selection: $relationship) {
                        ForEach(relationships, id: \.self) { rel in
                            Text(rel).tag(rel)
                        }
                    }
                }
                
                Section(header: Text("Connection"), footer: Text("Enter the 6-digit access code from their profile to link accounts.")) {
                    TextField("Access Code", text: $accessCode)
                        .autocapitalization(.allCharacters)
                        .focused($focusedField, equals: .accessCode)
                        .submitLabel(.done)
                        .onSubmit { focusedField = nil }
                }
                
                if let error = errorMessage {
                    Section {
                        Text(error)
                            .foregroundColor(.red)
                            .font(.caption)
                    }
                }
                
                Section {
                    Button(action: {
                        HapticManager.shared.lightImpact()
                        addMember()
                    }) {
                        if isLoading {
                            ProgressView()
                                .progressViewStyle(CircularProgressViewStyle())
                        } else {
                            Text("Add Member")
                                .frame(maxWidth: .infinity)
                                .fontWeight(.bold)
                        }
                    }
                    .disabled(isLoading || name.isEmpty || email.isEmpty || accessCode.isEmpty)
                }
            }
            .navigationTitle("Add Member")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Cancel") {
                        dismiss()
                    }
                }
                ToolbarItem(placement: .keyboard) {
                    Button("Done") {
                        focusedField = nil
                    }
                }
            }
        }
    }
    
    func addMember() {
        isLoading = true
        errorMessage = nil
        
        Task {
            do {
                try await APIService.shared.addFamilyMember(
                    name: name,
                    email: email,
                    relationship: relationship,
                    accessCode: accessCode
                )
                await MainActor.run {
                    isLoading = false
                    dismiss()
                }
            } catch {
                await MainActor.run {
                    isLoading = false
                    errorMessage = error.localizedDescription
                }
            }
        }
    }
}
