#!/usr/bin/env python3
"""
Script para build automático do APK usando Cordova
"""

import os
import sys
import subprocess
import json
import shutil
from pathlib import Path

def run_command(command, cwd=None):
    """Executa comando e retorna resultado"""
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            cwd=cwd, 
            capture_output=True, 
            text=True,
            check=True
        )
        return True, result.stdout, result.stderr
    except subprocess.CalledProcessError as e:
        return False, e.stdout, e.stderr

def check_dependencies():
    """Verifica dependências necessárias"""
    print("🔍 Verificando dependências...")
    
    dependencies = {
        "node": "node --version",
        "npm": "npm --version",
        "cordova": "cordova --version",
        "java": "java -version",
        "android": "adb version"
    }
    
    missing = []
    
    for dep, cmd in dependencies.items():
        success, _, _ = run_command(cmd)
        if success:
            print(f"✅ {dep} encontrado")
        else:
            print(f"❌ {dep} NÃO encontrado")
            missing.append(dep)
    
    if missing:
        print(f"\n❌ Dependências faltando: {', '.join(missing)}")
        print("\nInstale as dependências:")
        print("1. Node.js: https://nodejs.org/")
        print("2. npm: incluído com Node.js")
        print("3. Cordova: npm install -g cordova")
        print("4. Java JDK: https://www.oracle.com/java/technologies/downloads/")
        print("5. Android SDK: https://developer.android.com/studio")
        return False
    
    print("✅ Todas dependências encontradas!")
    return True

def setup_cordova_project():
    """Configura projeto Cordova"""
    print("\n🏗️ Configurando projeto Cordova...")
    
    cordova_dir = Path("cordova_project")
    
    # Remove projeto anterior se existir
    if cordova_dir.exists():
        print("🗑️ Removendo projeto anterior...")
        shutil.rmtree(cordova_dir)
    
    # Cria novo projeto Cordova
    success, _, _ = run_command("cordova create cordova_project com.controleestoque.peso MonitorPeso")
    
    if not success:
        print("❌ Erro ao criar projeto Cordova")
        return False
    
    print("✅ Projeto Cordova criado!")
    
    # Copia config.xml
    shutil.copy("config.xml", "cordova_project/config.xml")
    
    # Adiciona plataformas
    print("\n📱 Adicionando plataformas...")
    
    platforms = ["android"]
    
    for platform in platforms:
        success, _, _ = run_command(f"cordova platform add {platform}", "cordova_project")
        if success:
            print(f"✅ Plataforma {platform} adicionada")
        else:
            print(f"❌ Erro ao adicionar plataforma {platform}")
            return False
    
    # Adiciona plugins
    print("\n🔌 Adicionando plugins...")
    
    plugins = [
        "cordova-plugin-whitelist",
        "cordova-plugin-splashscreen",
        "cordova-plugin-statusbar",
        "cordova-plugin-device",
        "cordova-plugin-network-information"
    ]
    
    for plugin in plugins:
        success, _, _ = run_command(f"cordova plugin add {plugin}", "cordova_project")
        if success:
            print(f"✅ Plugin {plugin} adicionado")
        else:
            print(f"❌ Erro ao adicionar plugin {plugin}")
    
    return True

def prepare_app():
    """Prepara o aplicativo para build"""
    print("\n⚙️ Preparando aplicativo...")
    
    # Cria diretório www se não existir
    www_dir = Path("cordova_project/www")
    www_dir.mkdir(exist_ok=True)
    
    # Copia arquivos do app mobile
    mobile_dir = Path("../mobile_app")
    
    if mobile_dir.exists():
        print("📁 Copiando arquivos do aplicativo...")
        
        # Remove conteúdo anterior
        for item in www_dir.glob("*"):
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                shutil.rmtree(item)
        
        # Copia novos arquivos
        shutil.copytree(mobile_dir, www_dir, dirs_exist_ok=True)
        print("✅ Arquivos copiados!")
    else:
        print("❌ Diretório mobile_app não encontrado")
        return False
    
    return True

def build_apk():
    """Build do APK"""
    print("\n🔨 Buildando APK...")
    
    success, stdout, stderr = run_command("cordova build android --release", "cordova_project")
    
    if success:
        print("✅ Build concluído com sucesso!")
        
        # Encontra o APK gerado
        apk_path = None
        for root, dirs, files in os.walk("cordova_project/platforms/android/app/build/outputs/apk/release"):
            for file in files:
                if file.endswith(".apk") and "unsigned" not in file:
                    apk_path = os.path.join(root, file)
                    break
        
        if apk_path:
            # Copia APK para diretório principal
            final_apk = "MonitorPeso_v1.0.0.apk"
            shutil.copy(apk_path, final_apk)
            print(f"✅ APK gerado: {final_apk}")
            print(f"📍 Local: {os.path.abspath(final_apk)}")
            return True
        else:
            print("❌ APK não encontrado no diretório de build")
            return False
    else:
        print(f"❌ Erro no build:")
        print(stderr)
        return False

def sign_apk():
    """Assina APK (opcional)"""
    print("\n✍️ Assinando APK...")
    
    # Gera keystore se não existir
    keystore_path = "monitor-peso.keystore"
    
    if not Path(keystore_path).exists():
        print("🔑 Gerando keystore...")
        success, _, _ = run_command(
            f'keytool -genkey -v -keystore {keystore_path} -alias monitor-peso -keyalg RSA -keysize 2048 -validity 10000 -storepass monitor123 -keypass monitor123 -dname "CN=Monitor Peso, OU=IoT, O=Controle Estoque, L=Niteroi, ST=RJ, C=BR"'
        )
        
        if not success:
            print("❌ Erro ao gerar keystore")
            return False
    
    # Assina APK
    apk_unsigned = "cordova_project/platforms/android/app/build/outputs/apk/release/app-release-unsigned.apk"
    apk_signed = "MonitorPeso_v1.0.0_signed.apk"
    
    if Path(apk_unsigned).exists():
        success, _, _ = run_command(
            f'jarsigner -verbose -sigalg SHA1withRSA -digestalg SHA1 -keystore {keystore_path} -storepass monitor123 -keypass monitor123 {apk_unsigned} {apk_signed}'
        )
        
        if success:
            print("✅ APK assinado com sucesso!")
            return True
        else:
            print("❌ Erro ao assinar APK")
            return False
    else:
        print("❌ APK unsigned não encontrado")
        return False

def main():
    """Função principal"""
    print("🚀 Gerador de APK - Monitor de Peso IoT")
    print("=" * 50)
    
    # Verifica dependências
    if not check_dependencies():
        sys.exit(1)
    
    # Configura projeto Cordova
    if not setup_cordova_project():
        sys.exit(1)
    
    # Prepara aplicativo
    if not prepare_app():
        sys.exit(1)
    
    # Build APK
    if not build_apk():
        sys.exit(1)
    
    # Assina APK (opcional)
    if sign_apk():
        print("\n🎉 APK final gerado: MonitorPeso_v1.0.0_signed.apk")
        print("📱 Pronto para instalação em dispositivos Android!")
    
    print("\n✅ Processo concluído!")

if __name__ == "__main__":
    main()
