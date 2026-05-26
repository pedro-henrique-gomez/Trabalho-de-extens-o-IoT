# Como Gerar APK do Monitor de Peso IoT

## 📋 Pré-requisitos

### Dependências Obrigatórias

1. **Node.js** (v16+)
   ```bash
   # Windows: Baixe e instale de https://nodejs.org
   # Linux/Mac: 
   curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
   sudo apt-get install -y nodejs
   ```

2. **npm** (incluso com Node.js)
   ```bash
   npm --version
   ```

3. **Apache Cordova**
   ```bash
   npm install -g cordova
   ```

4. **Java JDK** (v8 ou superior)
   ```bash
   # Windows: Baixe e instale de https://www.oracle.com/java/technologies/downloads/
   # Linux: sudo apt install openjdk-11-jdk
   # Mac: brew install openjdk@11
   ```

5. **Android SDK** (via Android Studio)
   - Instale Android Studio: https://developer.android.com/studio
   - Configure ANDROID_HOME e PATH
   - Instale platform-tools e build-tools

6. **Gradle** (geralmente incluído com Android Studio)

### Verificação das Dependências

Execute o script para verificar:
```bash
python build_apk.py
```

## 🚀 Processo de Build

### Método 1: Script Automático (Recomendado)

1. **Navegue para o diretório cordova_app**
   ```bash
   cd cordova_app
   ```

2. **Execute o script de build**
   ```bash
   python build_apk.py
   ```

3. **Aguarde o processo**
   - O script verifica dependências
   - Cria projeto Cordova
   - Configura plataformas
   - Copia arquivos do app
   - Gera APK assinado

4. **APK gerado**
   - `MonitorPeso_v1.0.0_signed.apk`
   - Pronto para instalação

### Método 2: Manual Passo a Passo

#### 1. Criar Projeto Cordova
```bash
cordova create cordova_project com.controleestoque.peso MonitorPeso
cd cordova_project
```

#### 2. Configurar Plataformas
```bash
cordova platform add android
cordova platform add ios  # opcional
```

#### 3. Adicionar Plugins
```bash
cordova plugin add cordova-plugin-whitelist
cordova plugin add cordova-plugin-splashscreen
cordova plugin add cordova-plugin-statusbar
cordova plugin add cordova-plugin-device
cordova plugin add cordova-plugin-network-information
```

#### 4. Copiar Arquivos do App
```bash
# Copie conteúdo de ../mobile_app para www/
cp -r ../mobile_app/* www/
```

#### 5. Build do APK
```bash
# Debug
cordova build android

# Release
cordova build android --release
```

#### 6. Assinar APK
```bash
# Gerar keystore (primeira vez)
keytool -genkey -v -keystore monitor-peso.keystore -alias monitor-peso -keyalg RSA -keysize 2048 -validity 10000

# Assinar APK
jarsigner -verbose -sigalg SHA1withRSA -digestalg SHA1 -keystore monitor-peso.keystore platforms/android/app/build/outputs/apk/release/app-release-unsigned.apk monitor-peso
```

## ⚙️ Configurações

### Variáveis de Ambiente

Configure as seguintes variáveis:

**Windows:**
```cmd
set ANDROID_HOME=C:\Users\SeuUsuario\AppData\Local\Android\Sdk
set PATH=%PATH%;%ANDROID_HOME%\tools;%ANDROID_HOME%\platform-tools
set JAVA_HOME=C:\Program Files\Java\jdk-11.0.12
```

**Linux/Mac:**
```bash
export ANDROID_HOME=$HOME/Android/Sdk
export PATH=$PATH:$ANDROID_HOME/tools:$ANDROID_HOME/platform-tools
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk
```

### Configuração do Gradle

O Cordova geralmente usa o Gradle incluído, mas você pode configurar:

```bash
export GRADLE_HOME=/path/to/gradle
export PATH=$PATH:$GRADLE_HOME/bin
```

## 🔧 Personalização

### Ícones e Splash Screens

Substitua os arquivos em:
- `cordova_app/icons/` - Ícones do app
- `cordova_app/splash/` - Telas de splash

### Configurações do Android

Edite `config.xml` para personalizar:

```xml
<widget id="com.seuapp.peso" version="1.0.0">
    <name>Seu App</name>
    <description>Sua descrição</description>
    
    <!-- Permissões -->
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    
    <!-- Orientação -->
    <preference name="Orientation" value="portrait" />
    
    <!-- Tema -->
    <preference name="android-theme" value="@android:style/Theme.Material.Light.NoActionBar" />
</widget>
```

## 🐛 Solução de Problemas

### Erro Comum: "ANDROID_HOME not set"

**Solução:**
```bash
# Encontre o caminho do Android SDK
find / -name "android-sdk*" 2>/dev/null

# Configure a variável
export ANDROID_HOME=/caminho/para/android-sdk
```

### Erro Comum: "Java not found"

**Solução:**
```bash
# Verifique instalação
java -version

# Configure JAVA_HOME
export JAVA_HOME=/caminho/para/java
```

### Erro Comum: "Gradle build failed"

**Solução:**
```bash
# Limpe e tente novamente
cd cordova_project
cordova clean android
cordova build android --release
```

### Erro Comum: "Failed to install plugins"

**Solução:**
```bash
# Atualize Cordova
npm update -g cordova

# Limpe cache
cordova plugin list
cordova plugin remove nome-do-plugin
cordova plugin add nome-do-plugin
```

## 📱 Instalação do APK

### Via USB (Debug)
1. Habilite "Depuração USB" no dispositivo
2. Conecte ao computador
3. Instale o APK:
   ```bash
   adb install MonitorPeso_v1.0.0_signed.apk
   ```

### Via Download
1. Envie o APK para o dispositivo
2. Habilite "Instalação de fontes desconhecidas"
3. Toque no APK para instalar

### Play Store (Publicação)

Para publicar na Play Store:

1. **Assine o APK com sua chave**
2. **Crie conta de desenvolvedor Google Play**
3. **Faça upload do APK**
4. **Preencha informações da loja**
5. **Publique**

## 📊 Estrutura de Arquivos Gerados

```
cordova_app/
├── build_apk.py              # Script de build automático
├── config.xml               # Configuração Cordova
├── package.json             # Dependências
├── icons/                  # Ícones do app
├── splash/                 # Telas de splash
├── cordova_project/         # Projeto Cordova gerado
│   ├── platforms/
│   │   └── android/
│   │       └── app/build/outputs/apk/
│   ├── www/                # Arquivos do app copiados
│   └── plugins/            # Plugins Cordova
├── MonitorPeso_v1.0.0_signed.apk  # APK final
└── README.md               # Este arquivo
```

## 🔄 Atualização do App

Para atualizar o aplicativo:

1. **Modifique os arquivos** em `../mobile_app/`
2. **Execute o build novamente**:
   ```bash
   python build_apk.py
   ```
3. **Instale a nova versão** sobre a anterior

## 📝 Notas Importantes

- **Versão mínima Android**: API 22 (Android 5.1+)
- **Permissões**: Internet e estado da rede
- **Orientação**: Retrato apenas
- **Tema**: Material Design claro
- **Offline**: Funciona parcialmente offline via PWA

## 🆘️ Suporte

Caso encontre problemas:

1. Verifique as dependências
2. Consulte os logs de erro
3. Tente o build manual
4. Verifique configurações do Android SDK

---

**Este guia cobre o processo completo de geração do APK para o Monitor de Peso IoT.**
