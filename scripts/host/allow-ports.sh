#!/usr/bin/env bash
set -o errexit -o nounset -o pipefail

sudo mkdir --parents /etc/iptables
sudo tee /etc/iptables/allow-ports.rules <<'EOF'
*filter
--flush INPUT
--policy INPUT ACCEPT
--append INPUT --protocol udp --destination-port 8443 --match conntrack --ctstate DNAT --ctorigdstport 443 --jump ACCEPT
--append INPUT --protocol tcp --destination-port 8443 --match conntrack --ctstate DNAT --ctorigdstport 443 --jump ACCEPT
--append INPUT --protocol tcp --destination-port 8080 --match conntrack --ctstate DNAT --ctorigdstport 80 --jump ACCEPT
--append INPUT --match conntrack --ctstate RELATED,ESTABLISHED --jump ACCEPT
--append INPUT --protocol icmp --jump ACCEPT
--append INPUT --in-interface lo --jump ACCEPT
--append INPUT --protocol tcp --destination-port 22 --match conntrack --ctstate NEW --jump ACCEPT
--append INPUT --jump REJECT --reject-with icmp-host-prohibited
COMMIT
EOF

sudo tee /etc/iptables/allow-ports-v6.rules <<'EOF'
*filter
--flush INPUT
--policy INPUT ACCEPT
--append INPUT --protocol udp --destination-port 8443 --match conntrack --ctstate DNAT --ctorigdstport 443 --jump ACCEPT
--append INPUT --protocol tcp --destination-port 8443 --match conntrack --ctstate DNAT --ctorigdstport 443 --jump ACCEPT
--append INPUT --protocol tcp --destination-port 8080 --match conntrack --ctstate DNAT --ctorigdstport 80 --jump ACCEPT
--append INPUT --match conntrack --ctstate RELATED,ESTABLISHED --jump ACCEPT
--append INPUT --protocol ipv6-icmp --jump ACCEPT
--append INPUT --in-interface lo --jump ACCEPT
--append INPUT --protocol tcp --destination-port 22 --match conntrack --ctstate NEW --jump ACCEPT
--append INPUT --jump REJECT --reject-with icmp6-adm-prohibited
COMMIT
EOF

sudo tee /etc/systemd/system/allow-ports.service <<'EOF'
[Service]
Type=oneshot
ExecStart=iptables-restore --wait --noflush /etc/iptables/allow-ports.rules
ExecStart=ip6tables-restore --wait --noflush /etc/iptables/allow-ports-v6.rules

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl enable --now allow-ports.service
