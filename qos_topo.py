# -*- coding: utf-8 -*-
from mininet.topo import Topo

class QoSTopo(Topo):
    def build(self):
        h1 = self.addHost('h1')
        h3 = self.addHost('h3')

        s1 = self.addSwitch('s1')
        s2 = self.addSwitch('s2')
        s3 = self.addSwitch('s3')

        # Быстрый путь
        self.addLink(s1, s2, delay='1ms')

        # Медленный путь
        self.addLink(s1, s3, delay='10ms')
        self.addLink(s3, s2, delay='10ms')

        self.addLink(h1, s1)
        self.addLink(h3, s2)

topos = {'qos': QoSTopo}
