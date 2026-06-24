import tkinter as tk
from pysat.solvers import Glucose4
from copy import deepcopy
import random 

# INTEGRANTES DO GRUPO: Schontz, Taina e Rian

solver = Glucose4()
mapeamento = {}
contMap = 1

def representacaoPosicao(tempo, coordI, coordJ,  valor): # REPRESENTAÇÃO DE posição t_P_i_j_v = t = tempo, i e j = coordenada, v = valor
    return f"{tempo}_P_{coordI}_{coordJ}_{valor}"

def representacaoAcao(tempo, direcao): # REPRESENTAÇÃO DE AÇÃO t_A_C = CIMA/ t_A_B = BAIXO/ t_A_E = ESQUERDA/ t_A_D = DIREITA
    return f"{tempo}_A_{direcao}"

def adicionarMapeamentoPosicao(tempo, coordI, coordJ, valor): # adiciona a posicao no dicionario mapeamento, atribuindo um valor inteiro para funcionar no solver
    posicao = representacaoPosicao(tempo,coordI,coordJ,valor)
    global contMap
    mapeamento[posicao] = contMap
    contMap += 1

def adicionarMapeamentoAcao(tempo, direcao): # adiciona a acao no dicionario mapeamento, atribuindo um valor inteiro para funcionar no solver
    posicao = representacaoAcao(tempo,direcao)
    global contMap
    mapeamento[posicao] = contMap
    contMap += 1

def adicionarUmAUm(tempo): # adiciona todas as possibilidades de posicao e de acao em um devido tempo ao mapeamento
    for i in range(1,4):
        for j in range(1,4):
            for g in range(0, 9):
                adicionarMapeamentoPosicao(tempo, i, j, g)
    adicionarMapeamentoAcao(tempo, 'C')
    adicionarMapeamentoAcao(tempo, 'B')
    adicionarMapeamentoAcao(tempo, 'E')
    adicionarMapeamentoAcao(tempo, 'D')

def regraApenasUmaPosicao(tempo): # Essa regra diz que se um numero esta em uma posicao nenhum outro pode estar nessa mesma posicao durante o mesmo tempo. Apenas um numero por posicao
    for i in range(1,4):
        for j in range(1,4):
            for g in range(0,9):
                for n in range(0,9):
                    if g != n: # exita o caso: 1_P_1_1_4 -> -1_P_1_1_4
                        solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, g)], -mapeamento[representacaoPosicao(tempo, i, j, n)]]) # equivalente a exemplo: 1_P_1_1_4 -> -1_P_1_1_5
                    
def regraPeloMenosUmValor(tempo): # diz que em cada posicao tem que ter pelo menos um dos 9 valores validos usando a formula: 1_P_1_1_0 v ... v 1_P_1_1_8
    for i in range(1,4):
        for j in range(1,4):
            solver.add_clause([mapeamento[representacaoPosicao(tempo, i, j, 0)], mapeamento[representacaoPosicao(tempo, i, j, 1)], mapeamento[representacaoPosicao(tempo, i, j, 2)], mapeamento[representacaoPosicao(tempo, i, j, 3)], mapeamento[representacaoPosicao(tempo, i, j, 4)], mapeamento[representacaoPosicao(tempo, i, j, 5)], mapeamento[representacaoPosicao(tempo, i, j, 6)], mapeamento[representacaoPosicao(tempo, i, j, 7)], mapeamento[representacaoPosicao(tempo, i, j, 8)]])

def regraApenasUmValor(tempo): # Essa regra diz que se um numero esta em uma posicao esse numero nao pode estar em outra posicao durante o mesmo tempo. Sem repeticoes de numero
    for i in range(1,4):
        for j in range(1,4):
            coordenada = i*10 + j
            for x in range(1,4):
                for y in range(1,4):
                    coordenadaFalsa = x*10 + y
                    if coordenada != coordenadaFalsa:
                        for n in range(0,9):
                            solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, n)], -mapeamento[representacaoPosicao(tempo, x, y, n)]]) # equivalente a exemplo: 1_P_1_1_4 -> -1_P_1_2_4

def regraApenasUmaEPeloMenosUmaAcao(tempo): # essa funcao faz ao mesmo tempo a regra de apenas uma acao e a regra de pelo menos uma acao
    tipodirecoes = ('C', 'B', 'E', 'D')
    # diz que em cada tempo tem que ter pelo menos uma das 4 acoes validas usando a formula: 1_A_C v 1_A_B v 1_A_E v 1_A_D
    solver.add_clause([mapeamento[representacaoAcao(tempo, tipodirecoes[0])], mapeamento[representacaoAcao(tempo, tipodirecoes[1])], mapeamento[representacaoAcao(tempo, tipodirecoes[2])], mapeamento[representacaoAcao(tempo, tipodirecoes[3])]])
    for i in range(4):
        for j in range(4):
            if j != i: # evita situacoes como :  1_A_C -> -1_A_C
                 # diz que em cada tempo pode ter apenas uma acao
                solver.add_clause([-mapeamento[representacaoAcao(tempo, tipodirecoes[i])], -mapeamento[representacaoAcao(tempo, tipodirecoes[j])]]) # equvalente a exemplo: 1_A_C -> -1_A_D

def regraMudancaEstado(tempo): # regra para mudar o estado durante do tabuleiro depois de uma acao
    tipodirecoes = ('C', 'B', 'E', 'D')
    for i in range(1,4):
        for j in range(1,4):
            for acao in tipodirecoes:
                if acao == 'C':
                    if i!= 1:
                        for g in range(1,9): # equivalente a regra: 1_P_2_1_0 & 1_P_1_1_1 & 1_A_C -> 2_P_2_1_1 & 2_P_1_1_0
                            solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, i-1, j, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i-1, j, 0)]])
                            solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, i-1, j, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i, j, g)]])
                    else: # para caso de movimento impossivel, mantem o estado do objeto
                        solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i, j, 0)]])
                elif acao == 'B':
                    if i!= 3:
                        for g in range(1,9): # equivalente a regra: 1_P_2_1_1 & 1_P_1_1_0 & 1_A_B -> 2_P_2_1_0 & 2_P_1_1_1
                            solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, i+1, j, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i+1, j, 0)]])
                            solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, i+1, j, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i, j, g)]])
                    else: # para caso de movimento impossivel, mantem o estado do objeto
                        solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i, j, 0)]])
                elif acao == 'E':
                    if j != 1: 
                        for g in range(1,9): # equivalente a regra: 1_P_1_2_0 & 1_P_1_1_1 & 1_A_E -> 2_P_1_2_1 & 2_P_1_1_0
                            solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, i, j-1, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i, j-1, 0)]])
                            solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, i, j-1, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i, j, g)]])
                    else: # para caso de movimento impossivel, mantem o estado do objeto
                        solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i, j, 0)]])
                elif acao == 'D':
                    if j != 3:
                        for g in range(1,9): # equivalente a regra: 1_P_1_1_0 & 1_P_1_2_1 & 1_A_D -> 2_P_1_2_0 & 2_P_1_1_1
                            solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, i, j+1, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i, j+1, 0)]])
                            solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, i, j+1, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i, j, g)]])
                    else: # para caso de movimento impossivel, mantem o estado do objeto
                        solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, i, j, 0)]])

def regraMantemEstado(tempo): # regra para nao mudar o estado do objeto caso a acao nao afete a posicao
    tipodirecoes = ('C', 'B', 'E', 'D')
    for acao in tipodirecoes:
        for i in range (1,4):
            for j in range(1,4):
                coordenada0 = i *10 + j
                for x in range(1,4):
                    for y in range(1,4):
                        coordenadaG = x * 10 + y
                        if coordenada0 != coordenadaG:
                            for g in range(1,9):
                                if acao == 'C':
                                    if coordenada0 - 10 != coordenadaG : # equivalente a regra: 1_P_1_1_0 & 1_P_3_3_1 & 1_A_C -> 2_P_3_3_1
                                        solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, x, y, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, x, y, g)]])
                                elif acao == 'B':
                                    if coordenada0 + 10 != coordenadaG : # equivalente a regra: 1_P_1_1_0 & 1_P_3_3_1 & 1_A_B -> 2_P_3_3_1
                                        solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, x, y, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, x, y, g)]])
                                elif acao == 'E':
                                    if coordenada0 - 1!= coordenadaG  : # equivalente a regra: 1_P_1_1_0 & 1_P_3_3_1 & 1_A_E -> 2_P_3_3_1
                                        solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, x, y, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, x, y, g)]])
                                elif acao == 'D':
                                    if coordenada0 + 1!= coordenadaG  : # equivalente a regra: 1_P_1_1_0 & 1_P_3_3_1 & 1_A_D -> 2_P_3_3_1
                                        solver.add_clause([-mapeamento[representacaoPosicao(tempo, i, j, 0)], -mapeamento[representacaoPosicao(tempo, x, y, g)], -mapeamento[representacaoAcao(tempo, acao)], mapeamento[representacaoPosicao(tempo+1, x, y, g)]])                             

def resolver(inicio, fim): 
    tempo = 1
    while True:
        global solver
        solver = Glucose4()
        
        print(f"Procurando estado final com {tempo} P")
        
        for i in range(tempo + 1): # adiciona as regras e adiciona um a um de todos os tempos ate entao
            adicionarUmAUm(i)
            regraApenasUmaPosicao(i)
            regraPeloMenosUmValor(i)
            regraApenasUmValor(i)
        
        for i in range(tempo): # adiciona as regras de movimentacao, precisar ser de tempo diferente das outras por precisar do tempo + 1 nas regras
            regraApenasUmaEPeloMenosUmaAcao(i)
            regraMudancaEstado(i)
            regraMantemEstado(i)
        
        for i in range(1,4):
            for j in range(1,4): # Adiciona a situacao inicial e adiciona como deve estar com o tempo atual
                solver.add_clause([mapeamento[representacaoPosicao(tempo, i, j, fim[i-1][j-1])]])
                solver.add_clause([mapeamento[representacaoPosicao(0, i, j, inicio[i-1][j-1])]])
        
        if solver.solve(): # Verifica se e possivel resolver com as regras atuais, caso seja entra no caso do if e sai da funcao 
            print(f"Deu certo. Estado final com {tempo} passos.")
            modelo = solver.get_model()
            return modelo, tempo
        
        solver.delete() # Deleta tudo do solver para remover o tempo atual, caso isso nao ocorresse o programa iria tenta achar uma solucao para o primeiro tempo em todas as tentativas
        if tempo >= 31: # Matematicos ja provaram que na pior situacao um 8 puzzle levaria 31 movimentos, se passar disso o problema nao tem solucao
            print("Tem solucao nao. Limite maximo de 31 passos atingido.")
            return 
        
        tempo += 1

def mover(matriz, direcao_letra):
    pecas = deepcopy(matriz) #cria uma matriz pra não acabar mexendo com a original, aparentemente aquele comando de clonar as lista pra não mexer na original não dá certo em matriz e tem que usar essa biblioteca.

    for i in range(3): #pra achar o ZERO
        for j in range(3):
            if pecas[i][j] == 0:
                iz, jz = i, j
                break #achou e vaza
    
    if direcao_letra == 'C': pi, pj = iz - 1, jz #pi e pj é a posição da peça pra onde o zero vai, aqui basicamente diminui ou soma pra pega a posição da peça. nesse if de baixo que vai ser trocado as peças.
    elif direcao_letra == 'B': pi, pj = iz + 1, jz
    elif direcao_letra == 'E': pi, pj = iz, jz - 1
    elif direcao_letra == 'D': pi, pj = iz, jz + 1
    
    if 0 <= pi < 3 and 0 <= pj < 3: pecas[iz][jz], pecas[pi][pj] = pecas[pi][pj], pecas[iz][jz] #aqui é onde vai trocar as posições mesmo. olha se quando passou a posição do zero i ou j modificadas com - ou + não pulo fora da matriz, (esse if acho que dá pra apagar). 
    return pecas

class Interface:
    def __init__(self, master_window): #__init__ é o construtor da classe, tem como mexer no nome não.
        self.master = master_window #a janela que vai abrir 
        self.canvas = tk.Canvas(self.master, width=302, height=302, bg='black') #canvas é o que deixa desenhar e colocar texto
        self.canvas.pack(pady=10, padx=10) #dá o espaço pra aparecer alguma coisa, se tirar fica só a barra da janela. dá pra dizer que é a borda a partir do quadrado do canvas.
        self.info_label = tk.Label(self.master, text="", font=("Arial", 14))#cria um bloco que dá pra colocar texto, é o que vai aparecer em baixo com as letra lá. vai ser o texto e a fonte, o texto coloca mais abaixo lá
        self.info_label.pack(pady=5)#pra centralizar o texto na janela

    def bloco(self, pecas): #aqui é onde vai ficar organizando o tabuleito
        self.canvas.delete("all")#vai apagando o que tinha antes, só tirar pra ver o que acontece. tipo se o zero trocar com o 1, o 1 aparece 2 vezes porque o desenho anterior não foi apagado.
        for i in range(3):
            for j in range(3):
                #resumir essas linhas aqui é basicamente todos os blocos 100*100, o + 2 é tapa buraco. um acha a ponta superior esquerda e a outra a direira, dá pra testar diminuindo os numeros.
                x1, y1 = j * 100 + 2, i * 100 + 2 #esses + 2 pixels é pra centralizar os blocos, então fica torto no canvas
                x2, y2 = x1 + 100, y1 + 100 #aqui o inferior direito
                valor = pecas[i][j] #pega o numero que tá naquela "peça" ex o 2, ai vira str mais em baixo
                if valor != 0:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="white", outline="black", width=2)#desenha um quadrado branco com uma borda preta, tem rectangle pq não tem square
                    self.canvas.create_text((x1+x2)/2, (y1+y2)/2, text=str(valor), font=("Arial", 30, "bold"))#coloca o número da peça no centro do quadradro

    def iniciar_animacao(self, m, t, inicio):#inicia a animação da solução encontrada pelo solver
        self.solucao_modelo = m #recebe tipo o guia dos C, B, E e D que vão dá realmente na solução, só os positivos na realidade. sla, 80 é 1_A_C(aí o -81 que é o 1_A_B não pode e vice-versa). se tiver -71 não pode o no 2 o 2_A_E
        self.solucao_tempo = t #número de passos pro estado final
        self.pecas_inicial = deepcopy(inicio) #guarda o estado inicial pra mostrar na animação
        self.passo_atual = 0 #o passo atual da animação como 0
        self.executar_passo_animacao()

    def executar_passo_animacao(self):
        pecas_a_mostrar = deepcopy(self.pecas_inicial)#copia a matriz estado inicial

        for t_passado in range(self.passo_atual):
            for i in range(4):
                movimento = ('C', 'B', 'E', 'D')
                direcao = ("Cima", "Baixo", "Esqueda", "Direita")
                v = mapeamento[representacaoAcao(t_passado, movimento[i])] #pega o numero que representa a ação
                if self.solucao_modelo[v - 1] > 0: #olha no guia se essa ação tá positiva, se tiver negativa não coisa. o -1 é pra pegar o certo: tipo achou o 1, ele vai tá na posição 0 na realidade
                    pecas_a_mostrar = mover(pecas_a_mostrar, movimento[i]) #aplica o movimento
                    break

        self.bloco(pecas_a_mostrar) #movimenta o estado do tabuleiro para o passo indentificado

        if self.passo_atual == 0: self.info_label.config(text="Estado Inicial")#mostra o texto do estado quando for 0
        else: self.info_label.config(text=f"P {self.passo_atual}_A_{movimento[i]}: {direcao[i]}")#vai atualizando o texto

        if self.passo_atual < self.solucao_tempo: #olha se a animação ainda não terminou
            self.passo_atual += 1
            self.master.after(1500, self.executar_passo_animacao) #chama a animação a cada 1,5s
        else:
            self.info_label.config(text=f"Estado final em {self.solucao_tempo} passos") #mensagem final

def embaralhar(estado):
    tabuleiro = deepcopy(estado) #mesma coisa lá de cima

    for _ in range(100):
        dir = [] #direcoes que pode ir, tem como ter movimento contrario, se acontecer é foda.

        for i in range(3): #pra achar o ZERO
            for j in range(3):
                if tabuleiro[i][j] == 0:
                    iz, jz = i, j
                    break
        
        if iz > 0: dir.append('C') #olha quais direções são validas a partir do zero
        if iz < 2: dir.append('B')
        if jz > 0: dir.append('E')
        if jz < 2: dir.append('D') 

        direcao_random = random.choice(dir)
        tabuleiro = mover(tabuleiro, direcao_random) #chama o mover pra embaralhar
        
    return tabuleiro

estado_final = [[0, 1, 2], [3, 4, 5], [6, 7, 8]]
estado_inicial = embaralhar(estado_final)

resultado = resolver(estado_inicial, estado_final)

modelo_solucao, tempo_solucao = resultado

root = tk.Tk() #cria a janela principal
app = Interface(root) #instancia da classe, root seria qual janela que vai receber tal coisa. o app tá recebendo o objeto
app.iniciar_animacao(modelo_solucao, tempo_solucao, estado_inicial) #metodo que tá no objeto, lá na classe
root.mainloop() #puxa o loop
