# Instruções para Criar Repositório no GitHub

O repositório Git local já foi inicializado e o commit inicial foi feito. Siga os passos abaixo para criar o repositório no GitHub e fazer o upload dos arquivos.

## 📋 Passo 1: Criar Repositório no GitHub

1. Acesse https://github.com e faça login
2. Clique no botão **"+"** no canto superior direito
3. Selecione **"New repository"**
4. Configure o repositório:
   - **Repository name**: `Trabalho de extensão IoT`
   - **Description**: Sistema de controle de estoque IoT com ESP32, Flask, Blynk e app mobile
   - **Visibility**: ✅ Public (ou Private se preferir)
   - **NÃO marque** "Add a README file" (já temos um)
   - **NÃO marque** "Add .gitignore" (já criamos um)
   - **NÃO marque** "Choose a license" (opcional)
5. Clique em **"Create repository"**

## 📋 Passo 2: Conectar Repositório Local ao GitHub

Após criar o repositório, o GitHub mostrará instruções. Use os comandos abaixo no terminal:

```bash
cd C:\Users\phrib\CascadeProjects\controle-estoque-iot
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/Trabalho-de-extens-o-IoT.git
git push -u origin main
```

**Substitua `SEU_USUARIO` pelo seu nome de usuário do GitHub.**

## 📋 Passo 3: Verificar Upload

1. Acesse o repositório criado no GitHub
2. Verifique se todos os arquivos foram enviados
3. O repositório deve conter:
   - `README.md`
   - `esp32/` (código ESP32)
   - `backend/` (código Flask)
   - `frontend/` (interface web)
   - `mobile_app/` (app PWA)
   - `cordova_app/` (build APK)
   - `docs/` (documentação)
   - `requirements.txt`
   - `.gitignore`

## 📋 Passo 4: Configurar Repositório (Opcional)

### Adicionar Descrição
- Vá em **Settings** → **General**
- Adicione uma descrição detalhada
- Adicione site URL se tiver

### Adicionar Topics
- Vá em **Settings** → **Topics**
- Adicione tags: `iot`, `esp32`, `flask`, `python`, `blynk`, `stock-control`, `mobile-app`

### Adicionar License
- Vá em **Settings** → **General**
- Selecione uma licença (MIT é recomendada para projetos acadêmicos)

## 📋 Passo 5: Clonar em Outro Computador (Futuro)

Para clonar o repositório em outro computador:

```bash
git clone https://github.com/SEU_USUARIO/Trabalho-de-extens-o-IoT.git
cd Trabalho-de-extens-o-IoT
```

## 📋 Comandos Úteis Git

### Ver status
```bash
git status
```

### Ver commits
```bash
git log --oneline
```

### Adicionar mudanças
```bash
git add .
git commit -m "Descrição das mudanças"
git push
```

### Atualizar repositório local
```bash
git pull
```

## 📋 Solução de Problemas

### Erro: "remote origin already exists"
```bash
git remote remove origin
git remote add origin https://github.com/SEU_USUARIO/Trabalho-de-extens-o-IoT.git
```

### Erro: "failed to push"
```bash
git push -u origin main --force
```

### Erro de autenticação
- Configure credenciais do Git:
```bash
git config --global user.name "Seu Nome"
git config --global user.email "seu@email.com"
```

---

**Após seguir estes passos, seu projeto estará completo no GitHub!**
