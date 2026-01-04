# Hướng Dẫn Setup Cookies Cho Shopee Crawler

## Bước 1: Tạo File .env

Tạo file `.env` trong thư mục `Đồ án nhóm/backend/` với nội dung:

```env
SHOPEE_COOKIES=SPC_CDS_CHAT=6bf22a48-6eea-4594-a16b-3e8a31cf780d; SPC_CLIENTID=RGEzbndDR3phWnVHgmxcchokajxcssak; SPC_EC=.UDZnMzJWcnVKZHVLcW5Jak0E5Ch46z3Fv6mWcOq9/f9eozygmEm+2xmLHdL9s71PniV7anx3Ach1LESyDYkDN7DMXUvGB1cmK0nmLwdtLMR+U6gjVjE8CfzCoDET9YmLPo5S9BsEluPd0DB91eR9JNb+sH84ZfM7BKl9S6D+0jVgi4f/debWUydZI+Sfvc8t5nBpoeW9D2EZ0t+0fdQd8sMQusA6kTnETcfcWppwoCazatyBjCWXleWnII1eWr0I; SPC_F=Da3nwCGzaZuGG1XgSBsa3jKO5j1UKv9W; SPC_IA=1; SPC_R_T_ID=yqfxbGh9220vWP1hPzsv5xz0wN4ex4VYZ1ROYaDZu8zCkoiAnMzc83EVLBFTa54IVwjpG8yS+wg2dq4DDan9p/0aiblCmBoyseaIm8QrIAJFQkx2p7RWbJWsfWrZS5yNVwZ19g7lp3+C8TFUcPXLI/xXdc+d0upssV9F/7gxghg=; SPC_R_T_IV=WHdnN3ZhWXBpOVRTV1F1Qw==; SPC_SC_MAIN_SHOP_SA_UD=0; SPC_SC_SESSION=gzwym8u3EUz6vzvktIuGeZGMobIfjFlPqcOsFPFKx64A7MvTtzW5BCybW+kgoBX+HRFuwtkAwA5zeLFysjydT7BjxIB6fM933VvtDQF4XmNlieGQ2gchQEIhuorqQ1albkE4qecnmSBS25lJmAVrNzsMIaj69FfODrfJOpmc08KMQ4pdLSQExMyTRpWYVG/PgUplcOH9Hntd5o6AXr9V/BvQah+JrDLcGQDDk7U8VRhuSwCb5dUJcGGG9IYinHV27UyORlGHIcQE5DVBDsn+tdQ==_1_60802959; SPC_SEC_SI=v1-d1pZYk5sVlhkSW1CRTB3R3/XUVfIZR1u4JJDb0fj9GuRWhmgVB+TJToRNXH6Wz0tbXZi7wkAXqD+QCpK48wy6tFqCwR1+OJhRtyyxwnRSZU=; SPC_SI=TowdaQAAAABXVW9EcW1CcMXvRwAAAAAAZlJmUnNlQ00=; SPC_ST=.aWlOSkNVWUtaa0YxaVYxNNcu+WXcpla+D+XvMagdogCDPtjcXdjKh3rRImm/cvZZ95a9eDEeRbNoSf9BQhz9SvWHsZzEFBkETkNu5RY35XzujnbYatGXXb9biQKkKrFa2G/auOo/s78quAq3d75WkeanHPbn5clchBzdsjUrRPc4hbzznAfcwkt0j1Wl6gJIMhcJkK58FFMutn9MywvixfyxWbG+U4l9MmtWuxowkCiVAXdaJAV1VzAc7NCZNFa7; SPC_STK=sLffUdjUhs0AQi9QZAmmxHe4g+gQQsgMRyGxTkiIkFsbvQO/PcRbFUQgPjcOSzDhaLIlhm6ib210ZnvuxSIfJynzuAVzdrMRU62/zMuyQtYALU3LJyBqHgn7bQARfErqyBI0ZrEuVGJPjNynKTV7fEmzJwYL8XyrV1e9EW5A7y61uIToZUMIVhhe/OoerKQAZL24TRagqUerrlk+5PbEZW03mRaApVgQG+q+dOZte7efa2YupKPoZ8wb7lyyZqo8huxZpk0vuz0r1b5PuH2mGbMyddQVfofsnRjkZKGyV/D8V129Bxgc0E8DzRLgJOG9wtnBMs94qfP/T+wI67ybAqwNH9qJZaE0MUrOUjlMVPhukswQimhOQfeVNSgx+E7a2pu72V0WzKVfPO2iPk3pxOWk/lc3084ORjvJS7JcvFtlzVtevfg5bh/oJ6cTP6h14BjqJG2tjGistxmqcsU5OueVkILuSMqClax6mHShWbT8pfUE2Ym58CapPwQqLNC5; SPC_T_ID=yqfxbGh9220vWP1hPzsv5xz0wN4ex4VYZ1ROYaDZu8zCkoiAnMzc83EVLBFTa54IVwjpG8yS+wg2dq4DDan9p/0aiblCmBoyseaIm8QrIAJFQkx2p7RWbJWsfWrZS5yNVwZ19g7lp3+C8TFUcPXLI/xXdc+d0upssV9F/7gxghg=; SPC_T_IV=WHdnN3ZhWXBpOVRTV1F1Qw==; SPC_U=60802959
```

## Bước 2: Cài python-dotenv (Nếu Chưa Có)

```bash
pip install python-dotenv
```

## Bước 3: Restart Backend

Restart backend để load cookies từ file `.env`.

## Hoặc: Set Environment Variable Trực Tiếp

Nếu không muốn dùng file .env, có thể set trực tiếp trong terminal:

**Windows PowerShell:**
```powershell
$env:SHOPEE_COOKIES="SPC_CDS_CHAT=6bf22a48-6eea-4594-a16b-3e8a31cf780d; SPC_CLIENTID=RGEzbndDR3phWnVHgmxcchokajxcssak; ..."
```

**Windows CMD:**
```cmd
set SHOPEE_COOKIES=SPC_CDS_CHAT=6bf22a48-6eea-4594-a16b-3e8a31cf780d; SPC_CLIENTID=RGEzbndDR3phWnVHgmxcchokajxcssak; ...
```

**Linux/Mac:**
```bash
export SHOPEE_COOKIES="SPC_CDS_CHAT=6bf22a48-6eea-4594-a16b-3e8a31cf780d; SPC_CLIENTID=RGEzbndDR3phWnVHgmxcchokajxcssak; ..."
```

Sau đó chạy backend trong cùng terminal đó.

