from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.exceptions import InvalidSignature
from cryptography.fernet import Fernet


def dosya_oku(dosya_adi):
    with open(dosya_adi, "rb") as f:
        return f.read()

def dosya_yaz(dosya_adi, veri):
    with open(dosya_adi, "wb") as f:
        f.write(veri)

# şifreyi fernet nesnesine ata
secret_key = dosya_oku("secret.key")
fernet = Fernet(secret_key)

encrypted_pdf = dosya_oku("belge.enc")
encrypted_signature = dosya_oku("imza.enc")

# şifreyi atadığın fernet nesenesi ile şifreli veriyi çöz
decrypted_pdf = fernet.decrypt(encrypted_pdf)
decrypted_signature = fernet.decrypt(encrypted_signature)


dosya_yaz("belge_cozulmus.pdf", decrypted_pdf)
dosya_yaz("imza_cozulmus.bin", decrypted_signature)


print("Şifreli PDF ve imza başarıyla çözüldü.")
print("Oluşan dosyalar:")
print("- belge_cozulmus.pdf")
print("- imza_cozulmus.bin")


public_key_data = dosya_oku("public_key.pem")

public_key = serialization.load_pem_public_key(public_key_data)


# imzayı doğrula
try:
    public_key.verify(
        decrypted_signature,
        decrypted_pdf,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

    print("\nSONUÇ: İmza geçerli.")
    print("PDF doğru kişi tarafından imzalanmış ve değiştirilmemiştir.")

except InvalidSignature:
    print("\nSONUÇ: İmza geçersiz.")
    print("PDF değiştirilmiş olabilir veya imza bu public key'e ait değildir.")