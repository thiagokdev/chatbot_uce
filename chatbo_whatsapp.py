import datetime

# --- BANCO DE DADOS TEMPORÁRIO ---
# Guarda o estado da conversa de cada número de telefone
# Estrutura: { "numero_telefone": { "estado": "MENU", "dados": {} } }
estados_clientes = {}

# Listas para simular o armazenamento dos relatórios finais
registos_os = []
registos_portaria = []

def processar_mensagem(numero_cliente, texto_recebido):
    """
    Função principal que processa a mensagem de cada cliente de forma independente.
    """
    texto = texto_recebido.strip()
    
    # Se o cliente for novo, começa no Menu Principal
    if numero_cliente not in estados_clientes:
        estados_clientes[numero_cliente] = {"estado": "MENU_PRINCIPAL", "dados": {}}
        
    estado_atual = estados_clientes[numero_cliente]["estado"]
    dados = estados_clientes[numero_cliente]["dados"]
    
    # Comandos de emergência para voltar ao início
    if texto.lower() in ["menu", "reiniciar", "olá", "oi", "bom dia", "boa tarde"]:
        estados_clientes[numero_cliente] = {"estado": "MENU_PRINCIPAL", "dados": {}}
        return ("🤖 *Assistente Virtual*\n\n"
                "Olá! Seja bem-vindo. Como podemos ajudar hoje?\n\n"
                "*1* - Monitoramento / Suporte / Vendas\n"
                "*2* - Portaria Remota (Autorizar Entrada)\n\n"
                "Digite o número da opção desejada:")

    # --- FLUXO: MENU PRINCIPAL ---
    if estado_atual == "MENU_PRINCIPAL":
        if texto == "1":
            estados_clientes[numero_cliente]["estado"] = "MONIT_MENU"
            return ("--- 🛡️ MONITORAMENTO ---\n"
                    "*1* - Agendar Ordem de Serviço (Suporte Técnico)\n"
                    "*2* - Falar com o Financeiro\n"
                    "*3* - Nova Contratação / Vendas\n\n"
                    "Escolha uma opção:")
        elif texto == "2":
            estados_clientes[numero_cliente]["estado"] = "PORT_NOME"
            return "--- 🔑 PORTARIA REMOTA ---\nPara iniciar a liberação, por favor digite o seu *Nome Completo* (Morador):"
        else:
            return "⚠️ Opção inválida. Digite *1* para Monitoramento ou *2* para Portaria Remota."

    # --- FLUXO: MONITORAMENTO ---
    elif estado_atual == "MONIT_MENU":
        if texto == "1":
            estados_clientes[numero_cliente]["estado"] = "MONIT_OS_NOME"
            return "[🔧 Agendamento de OS]\nPor favor, digite o seu nome completo:"
        elif texto == "2":
            estados_clientes[numero_cliente]["estado"] = "MENU_PRINCIPAL"
            return "💵 *[Financeiro]*\nPara assuntos financeiros, entre em contacto com o WhatsApp: +55 (XX) 99999-1111\n\nDigite *Menu* para voltar ao início."
        elif texto == "3":
            estados_clientes[numero_cliente]["estado"] = "MENU_PRINCIPAL"
            return "🤝 *[Vendas]*\nInteressado nos nossos serviços? Fale com um consultor no WhatsApp: +55 (XX) 99999-2222\n\nDigite *Menu* para voltar ao início."
        else:
            return "⚠️ Opção inválida. Escolha 1, 2 ou 3."

    elif estado_atual == "MONIT_OS_NOME":
        dados["nome"] = texto
        estados_clientes[numero_cliente]["estado"] = "MONIT_OS_ENDERECO"
        return f"Obrigado, {texto}. Agora, digite o *Endereço* da residência:"

    elif estado_atual == "MONIT_OS_ENDERECO":
        dados["endereco"] = texto
        estados_clientes[numero_cliente]["estado"] = "MONIT_OS_DEFEITO"
        return "Por favor, descreva brevemente o *defeito ou problema* técnico:"

    elif estado_atual == "MONIT_OS_DEFEITO":
        dados["defeito"] = texto
        estados_clientes[numero_cliente]["estado"] = "MENU_PRINCIPAL" # Reseta para o menu após finalizar
        
        # Salva o registo
        os_finalizada = {
            "cliente": dados["nome"], "endereco": dados["endereco"], 
            "defeito": dados["defeito"], "data": datetime.date.today().strftime("%d/%m/%Y")
        }
        registos_os.append(os_finalizada)
        
        return (f"✅ *Ordem de Serviço Registada!*\n\n"
                f"👤 *Cliente:* {dados['nome']}\n"
                f"📍 *Endereço:* {dados['endereco']}\n"
                f"🛠️ *Problema:* {dados['defeito']}\n\n"
                f"A nossa equipa entrará em contacto em breve. Digite *Menu* se precisar de algo mais.")

    # --- FLUXO: PORTARIA REMOTA ---
    elif estado_atual == "PORT_NOME":
        dados["morador_nome"] = texto
        estados_clientes[numero_cliente]["estado"] = "PORT_CPF"
        return "Recebido. Agora, digite o seu *CPF*:"

    elif estado_atual == "PORT_CPF":
        dados["morador_cpf"] = texto
        estados_clientes[numero_cliente]["estado"] = "PORT_TIPO"
        return ("Qual é o tipo de liberação?\n"
                "*1* - Visita (Pessoa)\n"
                "*2* - Entrega (Encomenda / Delivery)")

    elif estado_atual == "PORT_TIPO":
        if texto == "1":
            estados_clientes[numero_cliente]["estado"] = "PORT_VISITANTE"
            dados["tipo"] = "Visita de Pessoa"
            return "Digite o *Nome Completo do Visitante*:"
        elif texto == "2":
            dados["tipo"] = "Entrega de Mercadoria"
            dados["visitante"] = "Entregador"
            estados_clientes[numero_cliente]["estado"] = "PORT_OBS"
            return "Digite alguma *Observação* específica (Ex: 'Deixar na casa 42' ou digite 'Nenhuma'):"
        else:
            return "⚠️ Opção inválida. Digite *1* para Visita ou *2* para Entrega."

    elif estado_atual == "PORT_VISITANTE":
        dados["visitante"] = texto
        estados_clientes[numero_cliente]["estado"] = "PORT_OBS"
        return "Digite alguma *Observação* ou procedimento específico (ou digite 'Nenhuma'):"

    elif estado_atual == "PORT_OBS":
        dados["obs"] = texto
        estados_clientes[numero_cliente]["estado"] = "MENU_PRINCIPAL"
        
        # Salva o registo da portaria
        liberacao_finalizada = {
            "morador": dados["morador_nome"], "cpf": dados["morador_cpf"],
            "tipo": dados["tipo"], "detalhe": dados["visitante"], "obs": dados["obs"],
            "hora": datetime.datetime.now().strftime("%H:%M:%S")
        }
        registos_portaria.append(liberacao_finalizada)
        
        return (f"✅ *Liberação Registada com Sucesso!*\n\n"
                f"🏠 *Morador:* {dados['morador_nome']}\n"
                f"📋 *Tipo:* {dados['tipo']} ({dados['visitante']})\n"
                f"📝 *Obs:* {dados['obs']}\n\n"
                f"A informação já foi enviada para o painel da Portaria Remota. Digite *Menu* para voltar.")

    return "Desculpe, ocorreu um erro técnico. Digite *Menu* para reiniciar."


# --- 📱 INTERFACE DE SIMULAÇÃO (TESTE NO PC) ---
if __name__ == "__main__":
    print("==================================================")
    print("📱 SIMULADOR DE WHATSAPP DO PARCEIRO DE PROGRAMAÇÃO")
    print("==================================================")
    print("Instruções: Digite as mensagens abaixo simulando um cliente real.")
    print("Para simular um cliente diferente, pode alterar o 'Número' quando solicitado.")
    print("Digite 'sair' para fechar o simulador.\n")
    
    # Forçamos o primeiro início enviando um "Olá" automático
    numero_teste = "5511999999999"
    print(f"--- Nova Mensagem recebida de [{numero_teste}] ---")
    resposta_inicial = processar_mensagem(numero_teste, "Olá")
    print(f"{resposta_inicial}\n")

    while True:
        msg = input(f"💬 Digite a resposta do cliente [{numero_teste}]: ")
        if msg.lower() == 'sair':
            print("Encerrando o simulador.")
            break
            
        resposta = processar_mensagem(numero_teste, msg)
        print("\n--------------------------------------------------")
        print(f"🤖 BOT RESPONDE PARA [{numero_teste}]:")
        print(f"{resposta}")
        print("--------------------------------------------------\n")