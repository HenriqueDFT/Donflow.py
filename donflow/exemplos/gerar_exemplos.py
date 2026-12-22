"""Gera os arquivos de exemplo do Donflow.

ATENÇÃO: nada aqui saiu do SIESTA. São dados de modelo, feitos para aprender a
usar as ferramentas. Não use estes números em trabalhos científicos.

Bandas e PDOS vêm de um modelo tight-binding de primeiros vizinhos para uma
folha tipo h-BN, com um orbital pz por átomo:

    E(k) = E0 ± sqrt(D² + t²|f(k)|²)

Uso:  python exemplos/gerar_exemplos.py
"""
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent

A = 2.504    # parâmetro de rede (Å)
T = 2.3      # hopping entre vizinhos (eV)
D = 2.3      # metade da diferença de energia entre B e N (eV); gap = 2D
E0 = -3.0    # centro do gap, usado como nível de Fermi (eV)

a1 = A * np.array([1.0, 0.0])
a2 = A * np.array([0.5, np.sqrt(3) / 2])
REC = 2 * np.pi * np.linalg.inv(np.array([a1, a2])).T   # vetores recíprocos


def modulo_f(k):
    """|1 + exp(ik·a1) + exp(ik·a2)|"""
    return np.abs(1 + np.exp(1j * k @ a1) + np.exp(1j * k @ a2))


def energia(k):
    """Metade da separação entre as duas bandas em cada k."""
    return np.sqrt(D**2 + (T * modulo_f(k))**2)


def caminho(n=60):
    """Caminho Gamma-M-K-Gamma: pontos k, distância percorrida e vértices."""
    G, M, K = np.zeros(2), 0.5 * REC[0], (2 * REC[0] + REC[1]) / 3
    trechos, dist, vertices = [], [], [0.0]
    for ini, fim in [(G, M), (M, K), (K, G)]:
        passo = np.linspace(0, 1, n, endpoint=False)[:, None]
        trechos.append(ini + passo * (fim - ini))
        dist.append(vertices[-1] + passo[:, 0] * np.linalg.norm(fim - ini))
        vertices.append(vertices[-1] + np.linalg.norm(fim - ini))
    trechos.append(G[None])
    dist.append([vertices[-1]])
    return np.vstack(trechos), np.concatenate(dist), vertices


def escrever_bands(arquivo, x, bandas, fermi, vertices, rotulos):
    """Formato .bands do SIESTA (energias absolutas, em eV)."""
    linhas = [f"  {fermi:.8f}", f"  {x[0]:.6f}  {x[-1]:.6f}",
              f"  {bandas.min():.6f}  {bandas.max():.6f}",
              f"  {bandas.shape[1]}  1  {len(x)}"]
    linhas += ["  " + "  ".join(f"{v:.6f}" for v in (xi, *b)) for xi, b in zip(x, bandas)]
    linhas.append(f"  {len(vertices)}")
    linhas += [f"  {v:.6f}   '{r}'" for v, r in zip(vertices, rotulos)]
    arquivo.write_text("\n".join(linhas) + "\n", encoding="utf-8")


def bandas_e_dos():
    pasta = AQUI / "bandas_dos"
    (pasta / "dos").mkdir(parents=True, exist_ok=True)

    ks, x, vertices = caminho()
    e = energia(ks)
    bandas = np.column_stack([E0 - e, E0 + e])
    escrever_bands(pasta / "hBN.bands", x, bandas, E0, vertices, ["Gamma", "M", "K", "Gamma"])

    # bands.dat: duas colunas por banda, com o nível de Fermi em zero
    blocos = ["\n".join(f"{xi:12.6f} {ei - E0:12.6f}" for xi, ei in zip(x, b)) for b in bandas.T]
    (pasta / "bands.dat").write_text("# modelo tight-binding: k, E - EF (eV)\n" + "\n\n".join(blocos) + "\n",
                                     encoding="utf-8")

    # PDOS: histograma na zona de Brillouin, alargado por gaussianas
    n = 400
    u = (np.arange(n) + 0.5) / n
    malha = np.stack(np.meshgrid(u, u), -1).reshape(-1, 2) @ REC
    e = energia(malha)
    grade = np.linspace(E0 - 10, E0 + 10, 801)
    de = grade[1] - grade[0]
    bordas = np.append(grade - de / 2, grade[-1] + de / 2)
    janela = np.arange(-60, 61) * de
    gauss = np.exp(-0.5 * (janela / 0.12)**2)
    gauss /= gauss.sum()

    def dos(energias, pesos):
        h, _ = np.histogram(energias, bordas, weights=pesos)
        return np.convolve(h / len(energias) / de * 2, gauss, "same")   # 2 = spin

    menor, maior = (1 - D / e) / 2, (1 + D / e) / 2
    boro = dos(E0 - e, menor) + dos(E0 + e, maior)
    nitrogenio = dos(E0 - e, maior) + dos(E0 + e, menor)

    # Arquivo .PDOS no formato XML do SIESTA
    s = ["<pdos>", "<nspin>1</nspin>", "<norbitals>2</norbitals>",
         f'<fermi_energy units="eV">{E0:.8f}</fermi_energy>',
         '<energy_values units="eV">', *[f"{v:.5f}" for v in grade], "</energy_values>"]
    for i, (simbolo, z, valores) in enumerate([("B", 5, boro), ("N", 7, nitrogenio)], 1):
        s += ["<orbital", f'index="{i}"', f'atom_index="{i}"', f'species="{simbolo}"', f'Z="{z}"',
              'position="0.0 0.0 0.0"', 'n="2"', 'l="1"', 'm="0"', 'z="1"', 'P="false"', ">",
              "<data>", *[f"{v:.6f}" for v in valores], "</data>", "</orbital>"]
    s.append("</pdos>")
    (pasta / "hBN.PDOS").write_text("\n".join(s) + "\n", encoding="utf-8")

    # O mesmo resultado que "Extrair PDOS e DOS" produz, já pronto para plotar
    for nome, valores in [("B_2p_pdos", boro), ("N_2p_pdos", nitrogenio), ("TOTAL_DOS", boro + nitrogenio)]:
        cab = f"# modelo tight-binding, nao e resultado do SIESTA\n#  Fermi energy :{E0:13.8f}  eV\n#\n"
        (pasta / "dos" / f"{nome}.dat").write_text(
            cab + "".join(f"{g:13.7f}{v:15.8f}\n" for g, v in zip(grade, valores)), encoding="utf-8")


def bicamada(d):
    """Quatro átomos: B e N embaixo, N e B em cima, separados por d (Å)."""
    lig = A / np.sqrt(3)
    return [("B", 0, 0, 0), ("N", 0, lig, 0), ("N", 0, 0, d), ("B", 0, lig, d)]


def escrever_xyz(arquivo, atomos, comentario):
    arquivo.write_text(f"{len(atomos)}\n{comentario}\n" +
                       "".join(f"{s:2s} {x:12.6f} {y:12.6f} {z:12.6f}\n" for s, x, y, z in atomos), encoding="utf-8")


def estrutura_e_cargas():
    pasta = AQUI / "estrutura_cargas"
    pasta.mkdir(exist_ok=True)
    atomos = bicamada(3.33)
    escrever_xyz(pasta / "hBN_bicamada.xyz", atomos, "estrutura de exemplo")

    especie = {"B": 1, "N": 2}
    # Cargas inventadas: a camada 1 cede 0,02 elétron para a camada 2 (Mulliken)
    mulliken = [2.690, 5.290, 5.310, 2.710]
    liquida = {"Hirshfeld": [0.205, -0.195, -0.205, 0.195], "Voronoi": [0.184, -0.176, -0.184, 0.176]}
    s = ["# ARQUIVO SINTETICO PARA APRENDER A USAR O DONFLOW. NAO SAIU DO SIESTA.",
         "%block ChemicalSpeciesLabel", " 1  5  B", " 2  7  N", "%endblock ChemicalSpeciesLabel",
         "%block AtomicCoordinatesAndAtomicSpecies"]
    s += [f" {x:.6f} {y:.6f} {z:.6f} {especie[e]}" for e, x, y, z in atomos]
    s += ["%endblock AtomicCoordinatesAndAtomicSpecies",
          "%block ExternalElectricField", " 0.000000 0.000000 0.000000 V/Ang", "%endblock ExternalElectricField",
          "", "mulliken: Atomic and Orbital Populations:", ""]
    for sim in "BN":
        s += [f"Species: {sim}", "Atom  Qatom"]
        s += [f"{i:4d} {mulliken[i - 1]:8.3f}" for i, a in enumerate(atomos, 1) if a[0] == sim]
        s.append("")
    s += ["mulliken: Qtot =       16.000", ""]
    for metodo, q in liquida.items():
        s += [f"{metodo} Net Atomic Populations:", "Atom #    Qatom  Species"]
        s += [f"{i:6d} {q[i - 1]:8.3f}  {a[0]}" for i, a in enumerate(atomos, 1)]
        s.append("")
    (pasta / "hBN_bicamada.out").write_text("\n".join(s) + "\n", encoding="utf-8")


def serie_campo():
    """Resposta linear: p = alfa·F e E = E(0) - alfa·F²/2."""
    alfa = 0.8                 # e·Å²/V
    debye = 4.80320            # 1 e·Å em Debye
    nome = "hBN_bicamada"
    for f in (0.0, 0.1, 0.2, 0.3, 0.4):
        pasta = AQUI / "serie_campo" / f"E_0p0000_0p0000_{f:.4f}".replace("0.", "0p")
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / f"{nome}.fdf").write_text(
            "# Entrada de exemplo, incompleta de proposito\n"
            f"SystemName   {nome}\nSystemLabel  {nome}\n"
            f"%block ExternalElectricField\n  0.000000 0.000000 {f:.6f} V/Ang\n%endblock ExternalElectricField\n",
            encoding="utf-8")
        (pasta / f"{nome}.out").write_text(
            "# ARQUIVO SINTETICO PARA APRENDER A USAR O DONFLOW. NAO SAIU DO SIESTA.\n"
            f"siesta: Electric dipole (Debye)  =  0.000000  0.000000  {alfa * f * debye:.6f}\n"
            "siesta: Final energy (eV):\n"
            f"siesta:         Total =  {-700 - alfa * f**2 / 2:.6f}\n"
            f"siesta:         Fermi =  {E0:.6f}\n"
            "timer: Elapsed wall time (sec) =  1.000\n", encoding="utf-8")
        escrever_xyz(pasta / f"{nome}.xyz", bicamada(3.33 - 0.05 * f), "estrutura de exemplo")
        meio = (4.0 - 1.5 * f) / 2
        k = np.linspace(0, 1, 11)
        faixa = 0.8 * np.sin(np.pi * k)**2
        escrever_bands(pasta / f"{nome}.bands", k,
                       np.column_stack([E0 - meio - faixa, E0 + meio + faixa]), E0, [0, 1], ["Gamma", "M"])


if __name__ == "__main__":
    bandas_e_dos()
    estrutura_e_cargas()
    serie_campo()
    print(f"Exemplos gravados em {AQUI}")
