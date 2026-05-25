package com.teo.kriptografi;
import org.bouncycastle.crypto.digests.SHAKEDigest;
import java.nio.charset.StandardCharsets;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);

        //Önce İçeri tüm parametreleri alıp basitinden bir doğrulama yaptım.
        System.out.print("Mesaji girin: ");
        String msg = scanner.nextLine();

        System.out.print("128 ya da 256 olacak şekilde SHAKE türünü girin: ");
        int shakeType = scanner.nextInt();

        System.out.print("Cikti uzunlugunu bit cinsinden girin: ");
        int bitLength = scanner.nextInt();
        
        if (shakeType != 128 && shakeType != 256) {System.out.println("Hata: Lutfen 128 ya da 256 giriniz");
            return;}

        if (bitLength <= 0) {System.out.println("Hata: Bit uzunlugu pozitif olmalidir.");
            return;}

        //Mesaji byte dizisine çeviriyoruz.
        byte[] input = msg.getBytes(StandardCharsets.UTF_8); 
        SHAKEDigest shake = new SHAKEDigest(shakeType);
        shake.update(input, 0, input.length); //absorb ediyoruz

        //Shake, byte formatında veri blokları üretiyor. Eğer 8'in katında veri uzunluğu istemezsek problem olur.
        //Bu yüzden mesela 58 bit istersek şu işlemleri yapıyoruz:
        //58 bit = 7 byte + 2 bit. Shake bize 8 byte verecek. Biz de 2 bit fazla üretiyoruz. 

        int byteLength = (bitLength + 7) / 8; //Gereken minimum byte sayısını bulmak için yukarı yuvarladım.
        byte[] output = new byte[byteLength];
        shake.doFinal(output, 0, byteLength); //squeeze ediyoruz. Output arrayine çıktıyı verdi

        //Şimdi bit sayımızdan daha fazlaya denk gelecek byte ürettiğimiz için fazlalık bitler oluştu.
        //Aşağıda ise taşma bitlerini maskeliyoruz. Opsiyonel olarak karşıma çıktığı için bu şekilde denemek istedim.
        
        int ekBitler = (8 - (bitLength % 8)) % 8; 
        if (ekBitler > 0) {
            int mask = 0xFF << ekBitler;
            output[output.length -1] = (byte) (output[output.length - 1] & mask);
        }

        //Mesaj alındı, istenilen sayıda bitlere çevrildi, arraye basıldı, fazlalık maskelendi. 
        //Şimdi ekrana basıyoruz.
        System.out.println("\n--- Sonuc ve Parametreler ---");
        System.out.println("Mesaj: " + msg);
        System.out.println("SHAKE Turu: SHAKE" + shakeType);
        System.out.println("Istenen uzunluk: " + bitLength + " bit");
        System.out.println("Uretilen Cikti:");
        System.out.println(toHex(output));

        scanner.close();
    }

    private static String toHex(byte[] data) {
        StringBuilder sb = new StringBuilder();
        for (byte b : data) {
            sb.append(String.format("%02x", b));
        }
        return sb.toString();
    }
}