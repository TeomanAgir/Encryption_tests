from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.fernet import Fernet

def dosya_oku(dosya_adi):
    with open(dosya_adi, "rb") as f:
        return f.read()

def dosya_yaz(dosya_adi, veri):
    with open(dosya_adi, "wb") as f:
        f.write(veri)


# Priv
private_key_data = dosya_oku("private_key.pem")

private_key = serialization.load_pem_private_key(
    private_key_data,
    password=None
)

pdf_data = dosya_oku("belge.pdf")

signature = private_key.sign(
    pdf_data,
    padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=padding.PSS.MAX_LENGTH
    ),
    hashes.SHA256()
)

dosya_yaz("imza.bin", signature)

print("PDF başarıyla imzalandı.")
print("imza.bin dosyası oluşturuldu.")


# simetrik şifreleme anahtarını yükle
secret_key = dosya_oku("secret.key")
fernet = Fernet(secret_key)


# pdf ve imzayı simetrik şifrele
encrypted_pdf = fernet.encrypt(pdf_data)
encrypted_signature = fernet.encrypt(signature)

dosya_yaz("belge.enc", encrypted_pdf)
dosya_yaz("imza.enc", encrypted_signature)

print("PDF ve imza başarıyla şifrelendi.")
print("Oluşan dosyalar:")
print("- belge.enc")
print("- imza.enc")