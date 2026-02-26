import os
import psycopg2
from psycopg2.extras import RealDictCursor

DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_PORT = os.environ.get('DB_PORT', '5432')
DB_NAME = os.environ.get('DB_NAME', 'Restaurantes')
DB_USER = os.environ.get('DB_USER', 'postgres')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'admin@123')




def get_connection():
    return psycopg2.connect(host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD)



def criar_tabela_se_nao_existe():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS restaurantes (
        id SERIAL PRIMARY KEY,
        nome TEXT UNIQUE NOT NULL,
        categoria TEXT,
        ativo BOOLEAN DEFAULT FALSE
    );
    """)
    conn.commit()
    cur.close()
    conn.close()

def carregar_restaurantes_do_db():
    global restaurantes
    conn = get_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute('SELECT nome, categoria, ativo FROM restaurantes ORDER BY nome')
    rows = cur.fetchall()
    restaurantes = [dict(nome=r['nome'], categoria=r['categoria'], ativo=r['ativo']) for r in rows]
    cur.close()
    conn.close()

def salvar_restaurante_no_db(nome, categoria, ativo=False):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute('INSERT INTO restaurantes (nome, categoria, ativo) VALUES (%s, %s, %s)', (nome, categoria, ativo))
        conn.commit()
    finally:
        cur.close()
        conn.close()

def atualizar_estado_no_db(nome, ativo):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute('UPDATE restaurantes SET ativo = %s WHERE nome = %s', (ativo, nome))
        conn.commit()
        return cur.rowcount
    finally:
        cur.close()
        conn.close()

def exibir_nome_do_programa():
    print("""
░██████╗░█████╗░██████╗░░█████╗░██████╗░  ███████╗██╗░░██╗██████╗░██████╗░███████╗░██████╗░██████╗
██╔════╝██╔══██╗██╔══██╗██╔══██╗██╔══██╗  ██╔════╝╚██╗██╔╝██╔══██╗██╔══██╗██╔════╝██╔════╝██╔════╝
╚█████╗░███████║██████╦╝██║░░██║██████╔╝  █████╗░░╚███╔╝░██████╔╝██████╔╝█████╗░░╚█████╗░╚█████╗░
░╚═══██╗██╔══██║██╔══██╗██║░░██║██╔══██╗  ██╔══╝░░░██╔██╗░██╔═══╝░██╔══██╗██╔══╝░░░╚═══██╗░╚═══██╗
██████╔╝██║░░██║██████╦╝╚█████╔╝██║░░██║  ███████╗██╔╝╚██╗██║░░░░░██║░░██║███████╗██████╔╝██████╔╝
╚═════╝░╚═╝░░╚═╝╚═════╝░░╚════╝░╚═╝░░╚═╝  ╚══════╝╚═╝░░╚═╝╚═╝░░░░░╚═╝░░╚═╝╚══════╝╚═════╝░╚═════╝░  
""")

def exibir_opcoes():
    print('1. Cadastrar restaurante')
    print('2. Listar restaurantes')
    print('3. Alternar estado do restaurante')
    print('4. Sair\n')

def finalizar_app():
    exibir_subtitulos('Finalizando o app')

def opcao_invalida():
    print('Opção inválida. Tente novamente.\n')
    voltar_menu_principal()

def exibir_subtitulos(texto):
    os.system('cls' if os.name == 'nt' else 'clear')
    linha = "*" * (len(texto))
    print(linha)
    print(texto)
    print(linha)
    print()

def voltar_menu_principal():
    input('Pressione Enter para voltar ao menu principal...')
    main()

def cadastrar_novo_restaurante():
    exibir_subtitulos('Cadastrar novo restaurante')
    nome_restaurante = input('Digite o nome do restaurante que deseja cadastrar: ')
    categoria = input(f'Digite o nome da categoria do restaurante "{nome_restaurante}": ')

    try:
        salvar_restaurante_no_db(nome_restaurante, categoria, ativo=False)
        print(f'Restaurante "{nome_restaurante}" cadastrado com sucesso!\n')
        restaurantes.append({'nome': nome_restaurante, 'categoria': categoria, 'ativo': False})
    except psycopg2.errors.UniqueViolation:
        print(f'Já existe um restaurante com o nome "{nome_restaurante}".')
    except Exception as e:
        print('Erro ao salvar no banco:', e)

    voltar_menu_principal()

def listar_restaurantes():
    # recarrega do DB antes de exibir para manter sincronizado
    try:
        carregar_restaurantes_do_db()
    except Exception:
        pass

    exibir_subtitulos('Lista de restaurantes cadastrados')
    print(f'{"Nome do restaurante".ljust(32)} | {"Categoria".ljust(20)} | Status')
    for restaurante in restaurantes:
        nome_restaurante = restaurante['nome']
        categoria = restaurante['categoria']
        ativo ='ativado'  if restaurante['ativo'] else 'desativado'
        print(f'- {nome_restaurante.ljust(30)} | {categoria.ljust(20)} | {ativo}')
    voltar_menu_principal()


def alternar_estado_do_restaurante():
    exibir_subtitulos('Alternando estado do restaurante')
    nome_restaurante = input('Digite o nome do restaurante que deseja ativar/desativar: ')
    restaurante_encontrado = False

    for restaurante in restaurantes:
        if nome_restaurante == restaurante['nome']:
            restaurante_encontrado = True
            restaurante['ativo'] = not restaurante['ativo']
            # atualiza no banco
            try:
                rows = atualizar_estado_no_db(nome_restaurante, restaurante['ativo'])
                if rows == 0:
                    print('Aviso: restaurante não encontrado no banco. Nenhuma linha atualizada.')
                else:
                    mensagem_estado = f'O restaurante {nome_restaurante} foi ativado com sucesso' if restaurante['ativo'] else f'O restaurante {nome_restaurante}  foi desativado com sucesso'
                    print(mensagem_estado)
            except Exception as e:
                print('Erro ao atualizar no banco:', e)
    if not restaurante_encontrado:
        print('O restaurante não foi encontrado.')


    voltar_menu_principal()


def escolher_opcao():
    try:
        opcao_escolhida = int(input('Escolha uma opção: '))

        if opcao_escolhida == 1: 
            cadastrar_novo_restaurante()
        elif opcao_escolhida == 2: 
            listar_restaurantes()
        elif opcao_escolhida == 3: 
            alternar_estado_do_restaurante()
        elif opcao_escolhida == 4: 
            finalizar_app()
        else:
            opcao_invalida()
    except ValueError:
        opcao_invalida()



def main():
    # inicializa banco e carrega restaurantes do DB (se possível)
    try:
        criar_tabela_se_nao_existe()
        carregar_restaurantes_do_db()
    except Exception as e:
        print('Aviso: não foi possível conectar ao banco de dados. O app continuará usando os dados em memória.')
        print('Erro:', e)
        input('Pressione Enter para continuar...')

    os.system('cls' if os.name == 'nt' else 'clear')
    exibir_nome_do_programa()
    exibir_opcoes()
    escolher_opcao()

if __name__ == '__main__':
    main()