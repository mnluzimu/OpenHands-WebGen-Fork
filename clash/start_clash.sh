echo "export http_proxy=http://127.0.0.1:7890" >> ~/.bashrc
echo "export https_proxy=http://127.0.0.1:7890" >> ~/.bashrc
. ~/.bashrc

cd /mnt/cache/luzimu/clash
./clash -d .