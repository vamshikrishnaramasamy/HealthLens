import SwiftUI
import ContactsUI

struct EmergencyContactsView: View {
    @State private var contacts: [EmergencyContact] = []
    @State private var isLoading = true
    @State private var showingAddOptions = false
    @State private var showingFamilyPicker = false
    @State private var showingManualEntry = false
    @State private var showingContactPicker = false
    
    var body: some View {
        List {
            Section(footer: Text("These contacts will be notified if you miss a scheduled medication dose by more than 30 minutes.")) {
                if contacts.isEmpty && !isLoading {
                    Text("No emergency contacts added")
                        .foregroundColor(.secondary)
                } else {
                    ForEach(contacts) { contact in
                        HStack {
                            VStack(alignment: .leading) {
                                Text(contact.name)
                                    .font(.headline)
                                Text(contact.relationship ?? "Contact")
                                    .font(.caption)
                                    .foregroundColor(.secondary)
                            }
                            Spacer()
                            VStack(alignment: .trailing) {
                                if let email = contact.email, !email.isEmpty {
                                    Text(email)
                                        .font(.caption)
                                        .foregroundColor(.secondary)
                                }
                                if let phone = contact.phone, !phone.isEmpty {
                                    Text(phone)
                                        .font(.caption)
                                        .foregroundColor(.secondary)
                                }
                            }
                        }
                    }
                    .onDelete(perform: deleteContact)
                }
            }
        }
        .navigationTitle("Emergency Contacts")
        .toolbar {
            ToolbarItem(placement: .navigationBarTrailing) {
                Button(action: { showingAddOptions = true }) {
                    Image(systemName: "plus")
                }
            }
        }
        .confirmationDialog("Add Contact", isPresented: $showingAddOptions) {
            Button("Pick from Contacts") { showingContactPicker = true }
            Button("Select Family Member") { showingFamilyPicker = true }
            Button("Enter Manually") { showingManualEntry = true }
            Button("Cancel", role: .cancel) { }
        }
        .sheet(isPresented: $showingContactPicker) {
            ContactPickerView { name, email, phone in
                addContact(name: name, email: email, phone: phone, relationship: "Phone Contact", source: "phone_contact")
            }
        }
        .sheet(isPresented: $showingFamilyPicker) {
            FamilyPickerView { member in
                addContact(name: member.name, email: member.email, phone: nil, relationship: member.relationship, source: "family")
            }
        }
        .sheet(isPresented: $showingManualEntry) {
            ManualContactEntryView { name, email, phone, relationship in
                addContact(name: name, email: email, phone: phone, relationship: relationship, source: "manual")
            }
        }
        .onAppear(perform: loadContacts)
    }
    
    func loadContacts() {
        isLoading = true
        Task {
            do {
                contacts = try await APIService.shared.fetchEmergencyContacts()
                isLoading = false
            } catch {
                print("Error loading contacts: \(error)")
                isLoading = false
            }
        }
    }
    
    func addContact(name: String, email: String?, phone: String?, relationship: String?, source: String) {
        Task {
            do {
                try await APIService.shared.addEmergencyContact(
                    name: name,
                    email: email,
                    phone: phone,
                    relationship: relationship,
                    source: source
                )
                loadContacts()
            } catch {
                print("Error adding contact: \(error)")
            }
        }
    }
    
    func deleteContact(at offsets: IndexSet) {
        let contactsToDelete = offsets.map { contacts[$0] }
        contacts.remove(atOffsets: offsets)
        
        Task {
            for contact in contactsToDelete {
                try? await APIService.shared.deleteEmergencyContact(contactId: contact.id)
            }
        }
    }
}

// Subviews
struct FamilyPickerView: View {
    var onSelect: (FamilyMember) -> Void
    @Environment(\.dismiss) var dismiss
    @State private var familyMembers: [FamilyMember] = []
    
    var body: some View {
        NavigationView {
            List(familyMembers) { member in
                Button(action: {
                    onSelect(member)
                    dismiss()
                }) {
                    HStack {
                        Text(member.name)
                        Spacer()
                        Text(member.relationship)
                            .foregroundColor(.secondary)
                    }
                }
            }
            .navigationTitle("Select Family Member")
            .toolbar {
                Button("Cancel") { dismiss() }
            }
            .task {
                do {
                    familyMembers = try await APIService.shared.fetchFamilyMembers()
                } catch {
                    print(error)
                }
            }
        }
    }
}

struct ManualContactEntryView: View {
    var onSave: (String, String?, String?, String) -> Void
    @Environment(\.dismiss) var dismiss
    @State private var name = ""
    @State private var email = ""
    @State private var phone = ""
    @State private var relationship = ""
    
    var body: some View {
        NavigationView {
            Form {
                TextField("Name", text: $name)
                TextField("Email", text: $email)
                    .keyboardType(.emailAddress)
                    .autocapitalization(.none)
                TextField("Phone", text: $phone)
                    .keyboardType(.phonePad)
                TextField("Relationship", text: $relationship)
            }
            .navigationTitle("Add Contact")
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Cancel") { dismiss() }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button("Save") {
                        onSave(name, email, phone, relationship)
                        dismiss()
                    }
                    .disabled(name.isEmpty)
                }
            }
        }
    }
}

struct ContactPickerView: UIViewControllerRepresentable {
    var onSelect: (String, String?, String?) -> Void
    
    func makeCoordinator() -> Coordinator {
        Coordinator(parent: self)
    }
    
    func makeUIViewController(context: Context) -> CNContactPickerViewController {
        let picker = CNContactPickerViewController()
        picker.delegate = context.coordinator
        picker.predicateForEnablingContact = NSPredicate(format: "emailAddresses.@count > 0 OR phoneNumbers.@count > 0")
        return picker
    }
    
    func updateUIViewController(_ uiViewController: CNContactPickerViewController, context: Context) {}
    
    class Coordinator: NSObject, CNContactPickerDelegate {
        var parent: ContactPickerView
        
        init(parent: ContactPickerView) {
            self.parent = parent
        }
        
        func contactPicker(_ picker: CNContactPickerViewController, didSelect contact: CNContact) {
            let name = "\(contact.givenName) \(contact.familyName)"
            let email = contact.emailAddresses.first?.value as String?
            let phone = contact.phoneNumbers.first?.value.stringValue
            
            parent.onSelect(name, email, phone)
        }
    }
}
