import requests

# Porta que você identificou
api_url = "http://127.0.0.1:53200/api/v1/profile/list"

try:
    response = requests.get(api_url)
    if response.status_code == 200:
        data = response.json()
        print("Sucesso! Lista de perfis encontrada:")
        # Isso vai te mostrar a estrutura real do JSON que o seu ixBrowser usa
        for p in data['data']:
            print(f"Nome: {p['profile_name']}, ID: {p['id']}")
    else:
        print(f"Erro {response.status_code}: {response.text}")
except Exception as e:
    print(f"Erro de conexão: {e}")