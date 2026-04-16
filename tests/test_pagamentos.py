import pytest
from app.pagamentos import (
    calcular_desconto,
    aplicar_juros_atraso,
    validar_metodo_pagamento,
    processar_reembolso
)

def test_calcular_desconto():
    # Arrange
    valor = 100
    percentual = 10

    # Act
    resultado = calcular_desconto(valor, percentual)

    # Assert
    assert resultado == 90


def test_aplicar_juros_atraso():
    # Arrange
    valor_pago   = 100
    dias_atraso  = 5
    dias_ok      = 0

    # Act
    resultado_com_atraso  = aplicar_juros_atraso(valor_pago, dias_atraso)
    resultado_sem_atraso  = aplicar_juros_atraso(valor_pago, dias_ok)

    # Assert
    # BUG CORRIGIDO: 100 + (100 * 0.01 * 5) = 105.0  (era 150.0 — ERRADO)
    assert resultado_com_atraso == 105.0
    assert resultado_sem_atraso == 100.0

def test_validar_metodo_pagamento():
    metodo_pix            = "pix"
    metodo_cartao_credito = "cartao_credito"
    metodo_cartao_debito  = "cartao_debito"
    metodo_boleto         = "boleto"

    # Arrange — métodos inválidos
    metodo_cheque         = "cheque"
    metodo_criptomoeda    = "bitcoin"
    metodo_vazio          = ""

    resultado_pix            = validar_metodo_pagamento(metodo_pix)
    resultado_cartao_credito = validar_metodo_pagamento(metodo_cartao_credito)
    resultado_cartao_debito  = validar_metodo_pagamento(metodo_cartao_debito)
    resultado_boleto         = validar_metodo_pagamento(metodo_boleto)

    # Act — inválidos
    resultado_cheque         = validar_metodo_pagamento(metodo_cheque)
    resultado_criptomoeda    = validar_metodo_pagamento(metodo_criptomoeda)
    resultado_vazio          = validar_metodo_pagamento(metodo_vazio)

    assert resultado_pix            is True,  "pix deve ser aceito"
    assert resultado_cartao_credito is True,  "cartao_credito deve ser aceito"
    assert resultado_cartao_debito  is True,  "cartao_debito deve ser aceito"
    assert resultado_boleto         is True,  "boleto deve ser aceito"

    # Assert — ramo False (rejeitados)
    assert resultado_cheque         is False, "cheque NÃO deve ser aceito"
    assert resultado_criptomoeda    is False, "bitcoin NÃO deve ser aceito"
    assert resultado_vazio          is False, "string vazia NÃO deve ser aceita"


def test_processar_reembolso():
    valor_pago_interior   = 350.75
    reembolso_interior    = 199.99

    # Arrange caso exato no limite superior válido
    valor_pago_limite     = 200.00
    reembolso_exato       = 200.00

    # Arrange caso que estoura a fronteira em R$ 1,00
    reembolso_estourado   = 201.00 

    resultado_interior  = processar_reembolso(valor_pago_interior, reembolso_interior)
    resultado_exato     = processar_reembolso(valor_pago_limite,   reembolso_exato)
    resultado_estourado = processar_reembolso(valor_pago_limite,   reembolso_estourado)

    assert resultado_interior == pytest.approx(150.76), \
        "Reembolso parcial deve retornar o saldo restante"

    # Assert fronteira exata: saldo deve ser 0.0 (reembolso total aceito)
    assert resultado_exato == pytest.approx(0.0), \
        "Reembolso igual ao valor pago deve ser aceito e retornar saldo 0.0"

    # Assert fronteira estourada: função deve retornar -1 (devolução irregular)
    assert resultado_estourado == -1, \
        "Reembolso R$1,00 acima do pago deve retornar -1 (irregular)" 
