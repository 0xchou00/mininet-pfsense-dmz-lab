#!/usr/bin/env python3

from mininet.net import Mininet
from mininet.node import RemoteController, OVSKernelSwitch
from mininet.link import Intf
from mininet.cli import CLI
from mininet.log import setLogLevel


def create_topology():
    net = Mininet(
        controller=RemoteController,
        switch=OVSKernelSwitch,
        build=False,
        autoSetMacs=True
    )

    print("*** Ajout du contrôleur Faucet distant")
    c0 = net.addController(
        'c0',
        controller=RemoteController,
        ip='10.30.40.33',   # IP de ta VM Faucet
        port=6653
    )

    print("*** Ajout des switches")

    # Core
    s1 = net.addSwitch(
        's1',
        dpid='0000000000000001',
        protocols='OpenFlow13'
    )

    # Distribution
    d1 = net.addSwitch(
        'd1',
        dpid='0000000000000002',
        protocols='OpenFlow13'
    )

    d2 = net.addSwitch(
        'd2',
        dpid='0000000000000003',
        protocols='OpenFlow13'
    )

    # Access
    a1 = net.addSwitch('a1', dpid='0000000000000011', protocols='OpenFlow13')
    a2 = net.addSwitch('a2', dpid='0000000000000012', protocols='OpenFlow13')
    a3 = net.addSwitch('a3', dpid='0000000000000013', protocols='OpenFlow13')
    a4 = net.addSwitch('a4', dpid='0000000000000014', protocols='OpenFlow13')

    print("*** Ajout des hôtes LAN Mininet")

    hosts = {}

    for i in range(1, 9):
        hosts[f'pc{i}'] = net.addHost(
            f'pc{i}',
            ip=f'10.0.3.{10 + i}/24',
            defaultRoute='via 10.0.3.1'
        )

    print("*** Création des liens Core <-> Distribution")

    net.addLink(s1, d1)
    net.addLink(s1, d2)

    print("*** Création des liens Distribution <-> Access")

    net.addLink(d1, a1)
    net.addLink(d1, a2)

    net.addLink(d2, a3)
    net.addLink(d2, a4)

    print("*** Connexion Access <-> PCs")

    net.addLink(a1, hosts['pc1'])
    net.addLink(a1, hosts['pc2'])

    net.addLink(a2, hosts['pc3'])
    net.addLink(a2, hosts['pc4'])

    net.addLink(a3, hosts['pc5'])
    net.addLink(a3, hosts['pc6'])

    net.addLink(a4, hosts['pc7'])
    net.addLink(a4, hosts['pc8'])

    print("*** Ajout de l'uplink vers pfSense LAN")
    print("*** ens37 -> VMnet10 -> pfSense LAN 10.0.3.1")

    Intf('ens37', node=s1)

    print("*** Démarrage du réseau")

    net.build()

    c0.start()
    s1.start([c0])
    d1.start([c0])
    d2.start([c0])
    a1.start([c0])
    a2.start([c0])
    a3.start([c0])
    a4.start([c0])

    print("\n*** Topologie prête")
    print("*** pfSense LAN : 10.0.3.1")
    print("*** Kali DMZ    : 10.0.4.10")
    print("*** Test       : pc1 ping -c 3 10.0.3.1")
    print("*** Test       : pc1 ping -c 3 10.0.4.10")
    print("*** Service    : pc1 curl http://10.0.4.10")

    CLI(net)

    print("*** Arrêt du réseau")
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    create_topology()