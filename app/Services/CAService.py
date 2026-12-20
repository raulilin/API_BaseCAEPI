from Services.BaseDadosCaEPI import BaseDadosCaEPI;
import io
import math
import pandas as pd
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

class CAService:    
    def __init__(self):        
        self.baseDados = BaseDadosCaEPI()
        self.baseDadosDF = self.baseDados.retornarBaseDados()
        self.dataAtualizacaoBase = self.baseDados.retornarDataAtualizacao()
        self._defineHorarioAtualizacao()

    def listarCAs(
        self,
        pagina: int = 1,
        tamanhoPagina: int = 20,
        busca: str | None = None,
    ) -> dict:
        dados = self.baseDadosDF

        if busca:
            busca = busca.strip()
            if busca:
                registroCA = dados['RegistroCA'].astype(str).str.contains(
                    busca,
                    case=False,
                    na=False,
                    regex=False,
                )
                nomeEquipamento = dados['NomeEquipamento'].astype(str).str.contains(
                    busca,
                    case=False,
                    na=False,
                    regex=False,
                )
                dados = dados[registroCA | nomeEquipamento]

        total = len(dados)
        inicio = (pagina - 1) * tamanhoPagina
        fim = inicio + tamanhoPagina

        return {
            'pagina': pagina,
            'tamanhoPagina': tamanhoPagina,
            'total': total,
            'totalPaginas': math.ceil(total / tamanhoPagina),
            'dataAtualizacaoBase': self.dataAtualizacaoBase,
            'dados': dados.iloc[inicio:fim].to_dict('records'),
        }
        
    def retornarTodasAtualizacoes(self, ca: str) -> list[dict]:
        dadosEPI = self.baseDadosDF.loc[self.baseDadosDF['RegistroCA'] == ca]            
        if dadosEPI.empty:
            return None
        return dadosEPI.to_dict('records')

    def retornarTodasInfoAtuais(self, ca: str) -> dict:
        dadosEPI = self.baseDadosDF.loc[self.baseDadosDF['RegistroCA'] == ca]        
        if dadosEPI.empty:
            return None
        
        return dadosEPI.iloc[-1].to_dict()
        
    def caValido(self, ca) -> bool:
        ca = self.retornarTodasInfoAtuais(ca)
        if ca:
            return ca['Situacao'] == 'VÁLIDO'    
        
    def exportarExcel(self, listaCAs: list[str], nomeArquivo: str) -> dict:
        df = self._filtrarPorCAs(listaCAs)        
        
        CAsNaoEncontrados = self._retornaCAsNaoEncontrado(df, listaCAs)
        if CAsNaoEncontrados != []:
            return {'success': False, 'CAsNaoEncontrados': CAsNaoEncontrados}
        
    # Converter o dataframe para um objeto Excel em memória
        output = io.BytesIO()
        writer = pd.ExcelWriter(output, engine='xlsxwriter')
        df.to_excel(writer, sheet_name=nomeArquivo)
        
        writer.close()
        output.seek(0)

        return {"success": True, 'planilha': output}
    
    def exportarJson(self, listaCAs: list[str]) -> dict:
        df = self._filtrarPorCAs(listaCAs)
        CAsNaoEncontrados = self._retornaCAsNaoEncontrado(df, listaCAs)
        if CAsNaoEncontrados != []:
            return {'success': False, 'CAsNaoEncontrados': CAsNaoEncontrados}
        
        return {"success": True, "JSON": df.to_dict('records')}
            
    def _filtrarPorCAs(self, listaCAs: list[str]) -> pd.DataFrame:        
        df = self.baseDadosDF.loc[self.baseDadosDF['RegistroCA'].isin(listaCAs)]
        return df.drop_duplicates('RegistroCA', keep='last')
    
    def _retornaCAsNaoEncontrado(self, df: pd.DataFrame, listaCAs: list[str]) -> list[str]:       
        return [ca for ca in listaCAs if ca not in df['RegistroCA'].values]
    
    def _atualizarBaseDados(self):
        self.baseDados = BaseDadosCaEPI()
        self.baseDadosDF = self.baseDados.retornarBaseDados()
        self.dataAtualizacaoBase = self.baseDados.retornarDataAtualizacao()
        print("Base de Dados atualizada em", datetime.now())

    def _defineHorarioAtualizacao(self):
        horaAtualizacao = 20
        minutoAtualizacao = 10
        scheduler = BackgroundScheduler()
        scheduler.start()

        # É atualizado as 20h, mas resolvi dar uma margem de erro
        scheduler.add_job(self._atualizarBaseDados, 'cron', hour=horaAtualizacao, minute=minutoAtualizacao, day_of_week='0-6')

