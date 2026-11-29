/*
 * İlim Bahçesi – yerel (Android / iOS) ayar betiği
 * "npx cap add android" ve/veya "npx cap add ios" komutlarından SONRA çalıştır:
 *     npm run yerel-ayar
 * Tekrar çalıştırmak güvenlidir; zaten eklenmiş ayarları ikinci kez eklemez.
 */
const fs = require("fs");
const path = require("path");

const TARGET_SDK = 36; // Google Play, 31 Ağustos 2026'dan beri yeni uygulamalarda Android 16 (API 36) istiyor

const root = path.join(__dirname, "..");
let done = 0;

function patch(file, fn) {
  const p = path.join(root, file);
  if (!fs.existsSync(p)) { console.log("  atlandı (yok): " + file); return; }
  const before = fs.readFileSync(p, "utf8");
  const after = fn(before);
  if (after !== before) { fs.writeFileSync(p, after); console.log("  güncellendi: " + file); done++; }
  else console.log("  zaten tamam: " + file);
}

console.log("Android ayarları…");
patch("android/app/src/main/AndroidManifest.xml", x => {
  if (!x.includes("android:screenOrientation")) {
    x = x.replace(/<activity(\s)/, '<activity android:screenOrientation="portrait"$1');
  }
  // Dikey ekranı zorunlu donanım saymasın (Play engelini kaldırır)
  if (!x.includes("android.hardware.screen.portrait")) {
    x = x.replace("<application", '<uses-feature android:name="android.hardware.screen.portrait" android:required="false" />\n    <application');
  }
  return x;
});
patch("android/variables.gradle", x =>
  x.replace(/targetSdkVersion\s*=\s*\d+/, "targetSdkVersion = " + TARGET_SDK)
   .replace(/compileSdkVersion\s*=\s*\d+/, m => (parseInt(m.match(/\d+/)[0]) < TARGET_SDK ? "compileSdkVersion = " + TARGET_SDK : m)));

// Codemagic'te imzalı AAB: CM_KEYSTORE_* ortam değişkenlerinden imza, BUILD_NUMBER'dan sürüm kodu
patch("android/app/build.gradle", x => {
  if (!x.includes("CM_KEYSTORE_PATH")) {
    x = x.replace(/android\s*\{/, `android {
    signingConfigs {
        release {
            if (System.getenv("CM_KEYSTORE_PATH")) {
                storeFile file(System.getenv("CM_KEYSTORE_PATH"))
                storePassword System.getenv("CM_KEYSTORE_PASSWORD")
                keyAlias System.getenv("CM_KEY_ALIAS")
                keyPassword System.getenv("CM_KEY_PASSWORD")
            }
        }
    }`);
    x = x.replace(/buildTypes\s*\{\s*release\s*\{/, m => m + "\n            signingConfig signingConfigs.release");
  }
  if (process.env.BUILD_NUMBER) x = x.replace(/versionCode\s+\d+/, "versionCode " + process.env.BUILD_NUMBER);
  if (process.env.MARKETING_VERSION) x = x.replace(/versionName\s+"[^"]*"/, 'versionName "' + process.env.MARKETING_VERSION + '"');
  return x;
});

console.log("iOS ayarları…");
function setKey(x, key, valueXml) {
  const re = new RegExp("\\t?<key>" + key + "</key>\\s*(<string>[^<]*</string>|<true/>|<false/>|<array>[\\s\\S]*?</array>)\\n?");
  x = x.replace(re, "");
  const i = x.lastIndexOf("</dict>");
  return x.slice(0, i) + "\t<key>" + key + "</key>\n\t" + valueXml + "\n" + x.slice(i);
}
patch("ios/App/App/Info.plist", x => {
  x = setKey(x, "ITSAppUsesNonExemptEncryption", "<false/>");
  x = setKey(x, "CFBundleLocalizations", "<array>\n\t\t<string>tr</string>\n\t\t<string>en</string>\n\t</array>");
  x = setKey(x, "UIRequiresFullScreen", "<true/>");
  x = setKey(x, "UISupportedInterfaceOrientations", "<array>\n\t\t<string>UIInterfaceOrientationPortrait</string>\n\t</array>");
  x = setKey(x, "UISupportedInterfaceOrientations~ipad", "<array>\n\t\t<string>UIInterfaceOrientationPortrait</string>\n\t</array>");
  x = setKey(x, "CFBundleDisplayName", "<string>İlim Bahçesi</string>");
  return x;
});
// Sadece iPhone (iPad ekran görüntüsü gerekmesin)
patch("ios/App/App.xcodeproj/project.pbxproj", x =>
  x.replace(/TARGETED_DEVICE_FAMILY = "1,2";/g, "TARGETED_DEVICE_FAMILY = 1;"));

console.log(done ? "\nBitti. Şimdi: npx cap sync" : "\nDeğişiklik gerekmedi.");
