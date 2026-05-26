"""
ChaCha20 stream cipher — RFC 8439 uyumlu implementasyon.

Kaynaklar:
  RFC 8439 : https://datatracker.ietf.org/doc/html/rfc8439
  Tasarım  : https://loup-vaillant.fr/tutorials/chacha20-design
"""

import struct

# ── Modül sabitleri ───────────────────────────────────────────────────────────

# 32-bit taşmayı engellemek için maske; her toplama/kaydırma sonrası uygulanır.
_MASK32: int = 0xFFFF_FFFF

# "expand 32-byte k" — ChaCha20'nin sabit başlangıç sabiti.
# Üç işlevsel amacı var (RFC 8439 tasarım notlarından):
#   1. Saldırganın etkisini state'in yalnızca 1/4'üyle sınırlar (nonce/counter değil).
#   2. Tüm-sıfır başlangıç bloğunu engelleyerek zayıf anahtar senaryosunu kaldırır.
#   3. Başlangıç matrisine asimetri katar; bu da difüzyonu (karışımı) hızlandırır.
# Modül seviyesinde unpack edilir; her blok çağrısında tekrar ayrıştırma maliyeti olmaz.
_CONST_WORDS: tuple = struct.unpack("<4I", b"expand 32-byte k")


# ── Yardımcı: 32-bit döngüsel sola kaydırma ──────────────────────────────────

def rotl32(value: int, shift: int) -> int:
    # Sola taşan bitler sağ tarafa eklenir; böylece bit bilgisi kaybolmaz.
    # Bu işlem, ChaCha20'nin güvenlik analizinde kritik bir difüzyon aracıdır.
    return ((value << shift) | (value >> (32 - shift))) & _MASK32


# ── Çekirdek: Quarter Round ───────────────────────────────────────────────────

def quarter_round(state: list, a: int, b: int, c: int, d: int) -> None:
    """
    Dört state kelimesini ARX (Add-Rotate-XOR) zinciriyle karıştırır; state yerinde değişir.

    RFC 8439 Bölüm 2.1 adım sırası:
      a += b;  d ^= a;  d <<<= 16
      c += d;  b ^= c;  b <<<= 12
      a += b;  d ^= a;  d <<<= 8
      c += d;  b ^= c;  b <<<= 7

    Kaydırma miktarları (16, 12, 8, 7) deneysel olarak seçilmiş; Salsa20 tasarımından miras
    alınmış ve maksimum çığ etkisi (avalanche) için optimize edilmiştir.
    """
    # Yerel değişkenlere çekiyoruz: Python'da liste indeksleme her erişimde bir dereference
    # maliyeti taşır. 4 okuma + yerel işlem + 4 yazma, 12 okuma + 8 yazmadan daha hızlıdır.
    sa, sb, sc, sd = state[a], state[b], state[c], state[d]

    sa = (sa + sb) & _MASK32
    sd = rotl32(sd ^ sa, 16)

    sc = (sc + sd) & _MASK32
    sb = rotl32(sb ^ sc, 12)

    sa = (sa + sb) & _MASK32
    sd = rotl32(sd ^ sa, 8)

    sc = (sc + sd) & _MASK32
    sb = rotl32(sb ^ sc, 7)

    # Sonuçları geri yaz; tek seferde 4 atama, ayrı ayrı 4 atamadan daha temizdir.
    state[a], state[b], state[c], state[d] = sa, sb, sc, sd


# ── Çekirdek: 64-byte keystream bloğu üret ───────────────────────────────────

def chacha20_block(key: bytes, counter: int, nonce: bytes) -> bytes:
    """
    Verilen (key, counter, nonce) üçlüsü için 64 byte keystream üretir.

    State matrisi düzeni (RFC 8439 Bölüm 2.3):
      ┌─────────────┬─────────────┬─────────────┬─────────────┐
      │ const[0]    │ const[1]    │ const[2]    │ const[3]    │  kelime  0– 3
      │ key[0]      │ key[1]      │ key[2]      │ key[3]      │  kelime  4– 7
      │ key[4]      │ key[5]      │ key[6]      │ key[7]      │  kelime  8–11
      │ counter     │ nonce[0]    │ nonce[1]    │ nonce[2]    │  kelime 12–15
      └─────────────┴─────────────┴─────────────┴─────────────┘
    """
    # Girdi doğrulama — algoritma sınırlarını ihlal eden girdiler sessizce yanlış çıktı üretir;
    # erken hata fırlatmak hata ayıklamayı kolaylaştırır.
    if not isinstance(key, bytes) or len(key) != 32:
        raise ValueError("key tam olarak 32 byte (256-bit) olmalıdır.")
    if not isinstance(nonce, bytes) or len(nonce) != 12:
        raise ValueError("nonce tam olarak 12 byte (96-bit) olmalıdır.")
    if not isinstance(counter, int) or not (0 <= counter <= _MASK32):
        raise ValueError("counter 0 ile 2^32-1 arasında tam sayı olmalıdır.")

    # State'i oluştur: sabitler (modülden) + anahtar + sayaç + nonce.
    # _CONST_WORDS modül yüklenirken bir kez unpack edildi; burada sadece list kopyası alıyoruz.
    state = list(_CONST_WORDS)
    state += list(struct.unpack("<8I", key))   # key → 8 adet 32-bit kelime
    state.append(counter)                       # sayaç tek 32-bit kelime
    state += list(struct.unpack("<3I", nonce))  # nonce → 3 adet 32-bit kelime

    # working_state: 20 round boyunca değişecek kopya.
    # Başlangıç state'i feed-forward adımı için ayrı tutuyoruz.
    working_state = state[:]

    # 20 round = 10 × "double round" (4 sütun + 4 çapraz quarter round).
    # Çift sayıda round kullanılmasının nedeni: tek round simetrik saldırılara açık kalır;
    # 20 bilinen en iyi kriptanalitik saldırılara karşı yeterli güvenlik marjı sağlar.
    for _ in range(10):
        # Sütun roundları — matrisin dikey sütunları karıştırılır
        quarter_round(working_state, 0, 4,  8, 12)
        quarter_round(working_state, 1, 5,  9, 13)
        quarter_round(working_state, 2, 6, 10, 14)
        quarter_round(working_state, 3, 7, 11, 15)

        # Çapraz roundlar — köşegenler karıştırılır; sütun-sonrası bağımsızlığı kırar
        quarter_round(working_state, 0, 5, 10, 15)
        quarter_round(working_state, 1, 6, 11, 12)
        quarter_round(working_state, 2, 7,  8, 13)
        quarter_round(working_state, 3, 4,  9, 14)

    # Feed-forward (mod-2^32 toplama): başlangıç state, working_state'e eklenir.
    # Bu adım olmadan round fonksiyonu tersine çevrilebilir olurdu; ekleme sayesinde
    # çıktıdan girdiyi elde etmek hesaplama açısından imkânsız hale gelir.
    output_words = [(working_state[i] + state[i]) & _MASK32 for i in range(16)]

    # 16 kelime × 4 byte = 64 byte; little-endian, RFC 8439 Bölüm 2.1.1 gereği.
    return struct.pack("<16I", *output_words)


# ── Şifreleme / Çözme ─────────────────────────────────────────────────────────

def chacha20_encrypt(key: bytes, nonce: bytes, data: bytes, initial_counter: int = 0) -> bytes:
    """
    ChaCha20 ile şifreleme veya çözme yapar — ikisi de aynı XOR işlemidir.

    XOR'un simetrik özelliği:  decrypt(key, nonce, encrypt(key, nonce, P)) == P

    initial_counter: RFC 8439'a göre varsayılan 0'dır. Bazı uygulamalar 1 kullanır;
    şifreleyen ve çözen tarafın aynı değeri kullanması zorunludur.
    """
    if not isinstance(data, bytes):
        raise TypeError("data bytes türünde olmalıdır.")

    output = bytearray()
    counter = initial_counter

    for offset in range(0, len(data), 64):
        block = data[offset:offset + 64]
        keystream = chacha20_block(key, counter, nonce)

        # Sayaç 32-bit sınırını aşarsa sıfıra döner; nonce değiştirilmeden maksimum
        # 2^32 × 64 byte = 256 GiB şifrelenebilir. Bu sınırı aşmak güvensizdir.
        counter = (counter + 1) & _MASK32

        # zip, son blok 64 byte'tan kısa olduğunda otomatik hizalar;
        # ayrıca len(block) ile kesme yapmaya gerek kalmaz.
        output.extend(b ^ k for b, k in zip(block, keystream))

    return bytes(output)


# Okunabilirlik için alias; şifre çözme işlemi şifrelemeyle özdeştir.
chacha20_decrypt = chacha20_encrypt


# ── Test & Demo ───────────────────────────────────────────────────────────────

def demo() -> None:
    """RFC 8439 resmi test vektörü + basit kullanım örneği."""

    # ── RFC 8439 Bölüm 2.4.2 Resmi Test Vektörü ──────────────────────────────
    # Bu vektör, implementasyonun standart ile tam uyumlu olduğunu kanıtlar.
    rfc_key   = bytes(range(32))                               # 0x00 … 0x1f
    rfc_nonce = bytes([0, 0, 0, 0,  0, 0, 0, 0x4a,  0, 0, 0, 0])
    rfc_plain = (
        b"Ladies and Gentlemen of the class of '99: "
        b"If I could offer you only one tip for the future, sunscreen would be it."
    )
    # Beklenen şifreli metin doğrudan RFC 8439 Ek A.2'den alınmıştır.
    rfc_expected = bytes.fromhex(
        "6e2e359a2568f98041ba0728dd0d6981"
        "e97e7aec1d4360c20a27afccfd9fae0b"
        "f91b65c5524733ab8f593dabcd62b357"
        "1639d624e65152ab8f530c359f0861d8"
        "07ca0dbf500d6a6156a38e088a22b65e"
        "52bc514d16ccf806818ce91ab7793736"
        "5af90bbf74a35be6b40b8eedf2785e42"
        "874d"
    )
    rfc_result = chacha20_encrypt(rfc_key, rfc_nonce, rfc_plain, initial_counter=1)
    print("RFC 8439 Test Vektörü :", "GECTI ✓" if rfc_result == rfc_expected else "BASARISIZ ✗")

    print()

    # ── Basit Şifreleme / Çözme Örneği ───────────────────────────────────────
    key   = b"0123456789ABCDEF0123456789ABCDEF"
    nonce = b"123456789012"
    plaintext = (
        "Constant kısmına çok takıldım "
        "ancak araştırma sonucunda arkasındaki mantığı bir miktar anladım"
    ).encode("utf-8")

    ciphertext = chacha20_encrypt(key, nonce, plaintext)
    decrypted  = chacha20_decrypt(key, nonce, ciphertext)

    print("PLAINTEXT :", plaintext.decode())
    print("CIPHERTEXT:", ciphertext.hex())
    print("DECRYPTED :", decrypted.decode())
    print("Sonuç     :", "Başarılı ✓" if decrypted == plaintext else "HATA ✗")


if __name__ == "__main__":
    demo()
