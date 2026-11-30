# Lab 8 - Docker va Jenkins CD Pipeline

Sinh vien: **Nong Van Nguyen - DTC235180138**. Docker Hub: **nguyen263**.

Huong dan goc: https://github.com/PhamThuongBlog/VHBTPM_DevOps_2026/blob/main/Labs/B%C3%A0i%208/Lab8_HuongDan.md

## Chay ung dung

```powershell
docker build -t devops-lab8-app:1.0 .
docker build -f Dockerfile.fat -t devops-lab8-app:fat .
docker compose up -d --build --wait
docker compose ps
Invoke-RestMethod http://localhost:18080/
Invoke-RestMethod http://localhost:18080/health
```

App truc tiep: http://localhost:3000. Nginx: http://localhost:18080. Redis chi mo trong mang Compose.
Cong 80 dang duoc XAMPP su dung, 8088 bi dich vu Windows chiem; chon 18080 da kiem tra trong.
Theo dung sample cua de, app chua doc/ghi Redis; Redis duoc kiem tra rieng bang `redis-cli ping`.

## CI va CD

| Tieu chi | CI | CD |
|---|---|---|
| Muc dich | Tich hop va kiem tra code | Phat hanh va trien khai phien ban |
| Dau vao | Commit ma nguon | Ma nguon/artifact da qua CI |
| Thao tac | Cai dependencies, build, test | Build image, push registry, deploy, verify |
| Dau ra | Artifact va ket qua test | Container ung dung dang chay |
| Loi dien hinh | Sai cu phap, test that bai | Loi dang nhap registry, trung cong, healthcheck fail |
| Dieu kien chuyen buoc | Test dat | Image push thanh cong va deploy healthy |

Lab 7 dung Java/Maven; Lab 8 dung Node.js. `Jenkinsfile.ci-cd` kiem tra Node.js trong container,
sau do goi job CD va truyen trang thai loi ve job CI. Khong chay Maven tren project Node.js.
Ban bonus truyen SHA commit da qua test sang CD qua SOURCE_COMMIT.

## Jenkins

- Controller Lab7: http://localhost:8080
- CD: http://localhost:8080/job/DevOps-Lab8-CD-Pipeline/
- CI+CD: http://localhost:8080/job/DevOps-Lab8-CI-CD-Pipeline/
- SCM: https://github.com/ngutr88/devops-lab8-cd-NongVanNguyen (private).
- Agent: `lab8-docker`, Dockerfile: `Dockerfile.jenkins-agent`.
- Credentials ID: `docker-hub-credentials_1`; Git dung `github-credentials` cua Lab7.
- CD trien khai ra http://localhost:3002, health endpoint `/health`.

Agent rieng dung Docker socket va group 0 de truy cap Docker Desktop; controller Lab7 giu nguyen.
Chi dung cau hinh nay cho moi truong lab tin cay. Khong can chmod 666 socket.
Script `scripts/setup-jenkins.py` danh cho may thuc hanh nay, doc credential da co trong
Docker Credential Manager, Git Credential Manager va `D:/Lab7-Devops/.private/services.json`.
Khong dua `.private`, token, mat khau vao Git hay ZIP nop bai.

Khoi dong lai agent sau khi don dep:

```powershell
./scripts/start-agent.ps1
```

Sau do vao Jenkins, chon Build with Parameters va DOCKER_USER=`nguyen263`.
`Docker Scan` thu chay Scout; neu khong co plugin thi ghi ro bo qua theo huong dan,
khong xem buoc nay la ket qua kiem tra bao mat da dat.

## Don dep

```powershell
./scripts/cleanup.ps1
```

Lenh dung/xoa container Lab8, giu images, volumes va du lieu Jenkins Lab7 de co the chay lai.
Minh chung truoc/sau don dep duoc luu trong `evidence/` va `screenshots/`.

## Dieu chinh ky thuat

- Node.js 24 thay Node.js 18; `npm ci --omit=dev` dung lockfile.
- Image production chay user 1001; dependencies va server duoc copy tuong ung.
- Compose doi Redis va app healthy truoc khi khoi dong dich vu phu thuoc.
- Healthcheck Jenkins doi container healthy va kiem tra cong publish 3002.
- Docker login cua pipeline dung thu muc tam va xoa sau khi push.
- `Dockerfile.fat` giu npm cache de so sanh that; khong them file rac de tang kich thuoc.
