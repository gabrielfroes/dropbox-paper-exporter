import dropbox
from dropbox.exceptions import AuthError, ApiError
import config

def debug_account():
    dbx = dropbox.Dropbox(config.DROPBOX_TOKEN)
    
    print("--- 🕵️ DIAGNÓSTICO DE CONTA ---")
    
    # 1. Teste da API específica do Paper (Legacy)
    print("\n1. Testando API 'Legacy Paper' (endpoint: paper/docs/list)...")
    try:
        result = dbx.paper_docs_list()
        print(f"   ✅ Sucesso na chamada. Docs encontrados IDs: {len(result.doc_ids)}")
        if len(result.doc_ids) > 0:
            print(f"   Exemplo de ID: {result.doc_ids[0]}")
    except ApiError as e:
        print(f"   ❌ Erro na API Paper: {e}")
        print("      (Isso geralmente indica falta do scope 'paper.docs.read')")

    # 2. Teste da API de Arquivos (New Paper)
    print("\n2. Testando API de Arquivos (buscando arquivos .paper)...")
    try:
        # Lista a raiz do Dropbox procurando arquivos .paper
        result_files = dbx.files_list_folder('', recursive=True, limit=20)
        paper_files_found = 0
        
        print("   Varrendo primeiros 20 arquivos da raiz...")
        for entry in result_files.entries:
            if isinstance(entry, dropbox.files.FileMetadata):
                if entry.name.endswith('.paper'):
                    paper_files_found += 1
                    print(f"   📄 Encontrado arquivo Paper moderno: {entry.path_display}")
        
        if paper_files_found == 0:
            print("   ⚠️ Nenhum arquivo '.paper' encontrado na raiz (nos primeiros 20 itens).")
        else:
            print(f"   ✅ Encontrados {paper_files_found} arquivos do tipo 'Novo Paper'.")

    except ApiError as e:
        print(f"   ❌ Erro na API Files: {e}")
        print("      (Verifique o scope 'files.content.read')")

if __name__ == "__main__":
    debug_account()