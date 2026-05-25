
import struct
# Biz word olarak listelemek istiyoruz. Bunları da byte dizisinden çıkartmak için ustruct.unpack kullandık

##işlemin ana hatlarından birisi. Bit düzeyinde kaydırma ve taşanı yakalama yapar. 0xffffffff maskesi, sonucu 32 bit içinde tutar.
def rotl32(value, shift):
    return ((value << shift) & 0xffffffff) | (value >> (32 - shift))


# ------------------------------------------------------------
# Quarter Round
def quarter_round(state, a, b, c, d):
    """
    kaynaklarda geçen quarter round işlemini böyle buldum.
    a += b; d ^= a; d <<< 16
    c += d; b ^= c; b <<< 12
    a += b; d ^= a; d <<< 8
    c += d; b ^= c; b <<< 7
    """

    state[a] = (state[a] + state[b]) & 0xffffffff #burada toplama işlemi yapılıyor ve sonuç 32 bit ile sınırlanıyor.
    state[d] ^= state[a] #XOR işlemi yapıyor.
    state[d] = rotl32(state[d], 16) #bitleri 16 bit sola kaydırıyor. otl32(value, shift) metodunda shift = 16 oldu.

    state[c] = (state[c] + state[d]) & 0xffffffff
    state[b] ^= state[c]
    state[b] = rotl32(state[b], 12) #diğerleri de karışıklığın artması için farklı değerlerde kaydırılıyor.

    state[a] = (state[a] + state[b]) & 0xffffffff
    state[d] ^= state[a]
    state[d] = rotl32(state[d], 8)

    state[c] = (state[c] + state[d]) & 0xffffffff
    state[b] ^= state[c]
    state[b] = rotl32(state[b], 7)


# ------------------------------------------------------------
# Bir adet 64 byte chacha20 keystream bloğu üret
def chacha20_block(key, counter, nonce):

    # Girdilerin tür kontrolleri (aslında gerek yoktu ama sağlam kazığa bağlıyorum)
    if not isinstance(key, bytes):
        raise TypeError("Key must be bytes.")
    if not isinstance(nonce, bytes):
        raise TypeError("Nonce must be bytes.")
    if not isinstance(counter, int):
        raise TypeError("Counter must be an integer.")

    if len(key) != 32:
        raise ValueError("Key must be exactly 32 bytes (256-bit).")
    if len(nonce) != 12:
        raise ValueError("Nonce must be exactly 12 bytes (96-bit).")
    if counter < 0 or counter > 0xffffffff:
        raise ValueError("Counter must fit in 32 bits.")

    
    # burası kafama çok takıldı ve biraz araştırdım. 
    # aslında teknik olarak bir şart olmasa da genellikle bu kullanılıyor.
    # yapay zeka da tam olarak açıklayamıyor. Sürekli olarak resmi dökümantasyona atıyor. Orada da detaylı açıklama yok.
    # Anladığım kadarıyla bu cümle bazı testler sonucunda en iyi sonuç veren karmaşıklığı yarattı. 
    # Blok içindeki simetriyi sağlamak için bunu seçmişler. 
    # Kriptorafi dünyasında böyle sabitler olabiliyormuş. AES ve SHA da da olduğunu okudum ama derinine inmedim.
    # (https://loup-vaillant.fr/tutorials/chacha20-design) makalesesindeki açıklamada geçen kısmı eklledim:
    #1- Reducing the amount of attacker controlled input. 
    # If this was a nonce or a counter, the attacker would control half the block. With the constant, he only gets a quarter.
    #2- it prevents the all-zero block
    #3- This constant has some “asymmetry” that should help the scrambling.
    constants = b"expand 32-byte k"


    # State oluşturma
    # "<" little-endian
    # "I" unsigned 32-bit int
    # Byte dizileri parça parça 32-bit word'lara dönüştürülüyor.
    state = list(struct.unpack("<4I", constants))   # 4 word sabit
    state += list(struct.unpack("<8I", key))        # 8 word key (dışarıdan aldığı key de 32 byte girişli, onu parçalayıp sıralıyor sadece)
    state += [counter]                              # 1 word counter
    state += list(struct.unpack("<3I", nonce))      # 3 word nonce
    #Burada bir liste oluşturduk. Bu listenin uzunluğu 16 eleman. Her eleman 1 word. Yani toplam 64 byte.
    

    # Çalışan state, orijinal state'in bir kopyası. 20 round boyunca çalışacak ve değişecek.
    # Başlangıç statei saklamamız lazım toplayacaz.
    working_state = state.copy() 


    # 20 round = 10 çift round
    for _ in range(10):
        #Sütun roundlar
        quarter_round(working_state, 0, 4, 8, 12)
        quarter_round(working_state, 1, 5, 9, 13)
        quarter_round(working_state, 2, 6, 10, 14)
        quarter_round(working_state, 3, 7, 11, 15)

        #Çapraz roundlar
        quarter_round(working_state, 0, 5, 10, 15)
        quarter_round(working_state, 1, 6, 11, 12)
        quarter_round(working_state, 2, 7, 8, 13)
        quarter_round(working_state, 3, 4, 9, 14)

    # Feed-forward addition
    # ayrıca bitleri maskelemeye devam. 32 bit.
    final_state = [
        (working_state[i] + state[i]) & 0xffffffff
        for i in range(16)
    ]

    # 16 kelime x 4 byte = 64 byte çıktı. Yine little endian formatında.
    return struct.pack("<16I", *final_state)


# ------------------------------------------------------------
# Şifreleme VE çözme fonksiyonu. Çift taraflı.
def chacha20_encrypt(key, nonce, data, initial_counter=1):
    """
    ciphertext = plaintext XOR keystream
    plaintext  = ciphertext XOR keystream
    """

    if not isinstance(data, bytes):
        raise TypeError("Data must be bytes.")

    output = bytearray()
    counter = initial_counter

    # 64-byte bloklar olduğunu söylüyoruz. Her blok için yeni keystream oluşturup counteri 1 arttırıyoruz.
    # Son blok 64 den kısa olabilir. O zaman da gereken kadar bir keystream kullanılacak.
    for offset in range(0, len(data), 64):
        block = data[offset:offset + 64]

        keystream = chacha20_block(key, counter, nonce)
        
        counter = (counter + 1) & 0xffffffff

        # Eğer son blok 64 byte'dan kısa ise 
        result_block = bytes(block[i] ^ keystream[i] for i in range(len(block)))
        output.extend(result_block)

    return bytes(output)



# ------------------------------------------------------------
#test
def demo():
    """
    - plaintext oluştur
    - şifrele
    - tekrar aynı fonksiyonla çöz
    """

    # 32 byte key
    key = b"0123456789ABCDEF0123456789ABCDEF"

    # 12 byte nonce
    nonce = b"123456789012"

    plaintext = (
        "Constant kısmına çok takıldım "
        "ancak araştırma sonucunda arkasındaki mantığı bir miktar anladım"
    ).encode("utf-8")


    ciphertext = chacha20_encrypt(key, nonce, plaintext, initial_counter=1)
    decrypted = chacha20_encrypt(key, nonce, ciphertext, initial_counter=1)

    print("PLAINTEXT:")
    print(plaintext.decode("utf-8"))
    print()

    print("CIPHERTEXT (hex):")
    print(ciphertext.hex())
    print()

    print("DECRYPTED:")
    print(decrypted.decode("utf-8"))
    print()

    
    if decrypted == plaintext:
        print("Sonuc: Cozme basarili. Plaintext geri elde edildi.")
    else:
        print("Sonuc: Hata var.") #çok detaya inmedim yeterli gördüm.


# çalıştır main
if __name__ == "__main__":
    demo()