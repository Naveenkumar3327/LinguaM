import os
import pandas as pd

def create_general_vocab():
    data = {
        "SourceText": [
            "Hello, how are you?",
            "What is your name?",
            "Thank you very much.",
            "Where is the nearest hospital?",
            "I need some water, please.",
            "வணக்கம், നിങ്ങൾ എങ്ങനെയിരിക്കുന്നു?",
            "உங்களுக்கு என்ன வேண்டும்?",
            "നമസ്കാരം, സുഖമാണോ?",
            "എനിക്ക് നിങ്ങളുടെ സഹായം വേണം.",
            "कृपया मेरी मदद करें।",
            "आपका नाम क्या है?",
            "मुझे पानी चाहिए।",
            "നിങ്ങളുടെ പേരെന്താണ്?",
            "നന്ദി",
            "സ്വാഗതം"
        ],
        "MalayalamTranslation": [
            "ഹലോ, സുഖമാണോ?",
            "നിങ്ങളുടെ പേരെന്താണ്?",
            "വളരെയധികം നന്ദി.",
            "ഏറ്റവും അടുത്തുള്ള ആശുപത്രി എവിടെയാണ്?",
            "ദയവായി എനിക്ക് കുറച്ച് വെള്ളം തരൂ.",
            "നമസ്കാരം, സുഖമാണോ?",
            "നിങ്ങൾക്ക് എന്താണ് വേണ്ടത്?",
            "നമസ്കാരം, സുഖമാണോ?",
            "എനിക്ക് നിങ്ങളുടെ സഹായം വേണം.",
            "ദയവായി എന്നെ സഹായിക്കൂ.",
            "നിങ്ങളുടെ പേരെന്താണ്?",
            "എനിക്ക് വെള്ളം വേണം.",
            "നിങ്ങളുടെ പേരെന്താണ്?",
            "നന്ദി",
            "സ്വാഗതം"
        ],
        "SourceLanguage": ["English", "English", "English", "English", "English", "Tamil", "Tamil", "Malayalam", "Malayalam", "Hindi", "Hindi", "Hindi", "Malayalam", "Malayalam", "Malayalam"]
    }
    df = pd.DataFrame(data)
    df.to_csv(os.path.join("datasets", "general_vocab.csv"), index=False, encoding="utf-8")
    print("Created general_vocab.csv")

def create_govt_terms():
    data = {
        "SourceText": [
            "Gazetted Officer",
            "Administrative Sanction",
            "Memorandum of Association",
            "Public Relations Department",
            "Right to Information Act",
            "Legislative Assembly",
            "Cabinet Meeting",
            "Official Gazette",
            "Self-financing Institution",
            "Local Self Government"
        ],
        "MalayalamTranslation": [
            "ഗസറ്റഡ് ഉദ്യോഗസ്ഥൻ",
            "ഭരണാനുമതി",
            "മെമ്മോറാണ്ടം ഓഫ് അസോസിയേഷൻ",
            "പി.ആർ.ഡി (പൊതുജനസമ്പർക്ക വകുപ്പ്)",
            "വിവരാവകാശ നിയമം",
            "നിയമസഭ",
            "മന്ത്രിസഭാ യോഗം",
            "ഔദ്യോഗിക ഗസറ്റ്",
            "സ്വയംഭരണ സ്ഥാപനം",
            "തദ്ദേശ സ്വയംഭരണം"
        ]
    }
    df = pd.DataFrame(data)
    df.to_csv(os.path.join("datasets", "govt_terms.csv"), index=False, encoding="utf-8")
    print("Created govt_terms.csv")

def create_medical_terms():
    data = {
        "SourceText": [
            "Cardiology Clinic",
            "Hypertension Treatment",
            "Diabetic Mellitus Care",
            "Pediatric Vaccination",
            "Physiotherapy Rehabilitation",
            "Outpatient Department",
            "Intensive Care Unit (ICU)",
            "Surgical Ward",
            "Medical Prescription",
            "Emergency Ward"
        ],
        "MalayalamTranslation": [
            "ഹൃദ്രോഗ ക്ലിനിക്ക്",
            "രക്തസമ്മർദ്ദ ചികിത്സ",
            "പ്രമേഹ പരിചരണം",
            "ശിശു വാക്സിനേഷൻ",
            "ഫിസിയോതെറാപ്പി പുനരധിവാസം",
            "ഒ.പി വിഭാഗം (ബാഹ്യരോഗി വിഭാഗം)",
            "തീവ്രപരിചരണ വിഭാഗം (ഐ.സി.യു)",
            "ശസ്ത്രക്രിയാ വാർഡ്",
            "മരുന്ന് കുറിപ്പടി",
            "അടിയന്തര വിഭാഗം"
        ]
    }
    df = pd.DataFrame(data)
    df.to_csv(os.path.join("datasets", "medical_terms.csv"), index=False, encoding="utf-8")
    print("Created medical_terms.csv")

def create_legal_terms():
    data = {
        "SourceText": [
            "High Court Appeal",
            "Affidavit Declaration",
            "Bail Application Petition",
            "Power of Attorney Deed",
            "Contract Agreement Document",
            "Judicial Magistrate Court",
            "Civil Dispute Case",
            "Criminal Prosecution Proceeding",
            "Legal Notice Demand",
            "Writ Petition Order"
        ],
        "MalayalamTranslation": [
            "ഹൈക്കോടതി അപ്പീൽ",
            "സത്യവാങ്മൂലം",
            "ജാമ്യാപേക്ഷ ഹർജി",
            "പവർ ഓഫ് അറ്റോർണി ആധാരം",
            "കരാർ ഉടമ്പടി പ്രമാണം",
            "ജുഡീഷ്യൽ മജിസ്ട്രേറ്റ് കോടതി",
            "സിവിൽ തർക്ക കേസ്",
            "ക്രിമിനൽ കേസ് നടപടി",
            "അഭിഭാഷക നോട്ടീസ്",
            "റിട്ട് ഹർജി ഉത്തരവ്"
        ]
    }
    df = pd.DataFrame(data)
    df.to_csv(os.path.join("datasets", "legal_terms.csv"), index=False, encoding="utf-8")
    print("Created legal_terms.csv")

if __name__ == "__main__":
    os.makedirs("datasets", exist_ok=True)
    create_general_vocab()
    create_govt_terms()
    create_medical_terms()
    create_legal_terms()
