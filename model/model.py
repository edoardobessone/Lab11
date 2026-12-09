from collections import deque
import networkx as nx
from database.dao import DAO


class Model:
    def __init__(self):
        self.G = nx.Graph()
        self._stazioni = []
        self._id_map = {}

    def build_graph(self, year: int):
        """
        Costruisce il grafo (self.G) delle stazioni considerando solo le tratte
        con campo `anno` <= year passato come argomento.
        Quindi il grafo avrà solo i nodi che appartengono almeno ad una tratta, non tutti quelli disponibili.
        :param year: anno limite fino al quale selezionare le tratte da includere.
        """
        self.G.clear()

        if not self._stazioni:
            self._stazioni = DAO.get_all_stazioni()
            self._id_map = {s.id: s for s in self._stazioni}

        tratte = DAO.get_tratte_fino_a(year)
        for t in tratte:
            s1 = self._id_map.get(t.id_stazione1)
            s2 = self._id_map.get(t.id_stazione2)
            if s1 is not None and s2 is not None:
                self.G.add_edge(s1, s2)

    def get_nodes(self):
        """
        Restituisce la lista delle stazioni presenti nel grafo.
        :return: lista delle stazioni presenti nel grafo.
        """
        return sorted(self.G.nodes(), key=lambda s: s.id)

    def get_num_neighbors(self, node):
        """
        Restituisce il grado (numero di vicini diretti) del nodo stazione.
        :param node: una stazione (cioè un nodo del grafo)
        :return: numero di vicini diretti del nodo indicato
        """
        return self.G.degree(node)

    def get_num_connected_components(self):
        """
        Restituisce il numero di componenti connesse del grafo.
        :return: numero di componenti connesse
        """
        return nx.number_connected_components(self.G)

    def get_reachable(self, start):
        """
        Esegue tutte e 3 le tecniche indicate nella traccia:
        * Metodi NetworkX: `bfs_tree()`
        * Algoritmo ricorsivo DFS
        * Algoritmo iterativo
        per ottenere l'elenco di stazioni raggiungibili da `start` e restituisce l'elenco calcolato.
        :param start: nodo di partenza, da non considerare nell'elenco da restituire.
        """
        a = self.get_reachable_bfs_tree(start)
        b = self.get_reachable_iterative(start)
        c = self.get_reachable_recursive(start)

        # Verifica che tutte e tre le tecniche trovino esattamente le stesse stazioni
        assert set(a) == set(b) == set(c)
        return a

    def get_reachable_bfs_tree(self, start):
        tree = nx.bfs_tree(self.G, start)
        nodes = list(tree.nodes())
        nodes.remove(start)
        return nodes

    def get_reachable_iterative(self, start):
        visitati = []
        da_visitare = deque([start])

        while da_visitare:
            corrente = da_visitare.popleft()
            if corrente not in visitati:
                visitati.append(corrente)
                for vicino in self.G.neighbors(corrente):
                    if vicino not in visitati:
                        da_visitare.append(vicino)

        visitati.remove(start)
        return visitati

    def get_reachable_recursive(self, start):
        visitati = []
        self._ricorsione_dfs(start, visitati)
        visitati.remove(start)
        return visitati

    def _ricorsione_dfs(self, nodo, visitati):
        visitati.append(nodo)
        for vicino in self.G.neighbors(nodo):
            if vicino not in visitati:
                self._ricorsione_dfs(vicino, visitati)