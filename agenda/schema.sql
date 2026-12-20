-- Agenda, fatia 1 (issue #23). Dados fictícios; banco descartável. Base: nexx-studio#8 (cbbd2b3, RR-01).
-- Tempo sempre em UTC (timestamptz); intervalos [início, fim). Cada serviço da loja tem N unidades internas
-- (uma por funcionário). Uma reserva ativa ocupa uma unidade; a EXCLUDE impede sobreposição na mesma unidade.
CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE IF NOT EXISTS loja (
    id text PRIMARY KEY,
    nome text NOT NULL,
    fuso text NOT NULL DEFAULT 'America/Sao_Paulo',
    abre time NOT NULL,
    fecha time NOT NULL,
    CHECK (abre < fecha)
);

CREATE TABLE IF NOT EXISTS servico (
    loja_id text NOT NULL REFERENCES loja (id),
    id text NOT NULL,
    duracao_min int NOT NULL CHECK (duracao_min > 0 AND duracao_min % 15 = 0),
    PRIMARY KEY (loja_id, id)
);

-- Unidade interna = um funcionário fictício que atende o serviço.
CREATE TABLE IF NOT EXISTS unidade (
    loja_id text NOT NULL,
    servico_id text NOT NULL,
    unit_no int NOT NULL CHECK (unit_no >= 1),
    funcionario text NOT NULL,
    PRIMARY KEY (loja_id, servico_id, unit_no),
    FOREIGN KEY (loja_id, servico_id) REFERENCES servico (loja_id, id)
);

-- Indisponibilidade de uma unidade (almoço escalonado, pausa individual). Afeta só aquela unidade.
CREATE TABLE IF NOT EXISTS bloqueio (
    loja_id text NOT NULL,
    servico_id text NOT NULL,
    unit_no int NOT NULL,
    periodo tstzrange NOT NULL CHECK (NOT isempty(periodo)),
    motivo text NOT NULL,
    FOREIGN KEY (loja_id, servico_id, unit_no) REFERENCES unidade (loja_id, servico_id, unit_no)
);

CREATE TABLE IF NOT EXISTS reserva (
    id uuid PRIMARY KEY,
    loja_id text NOT NULL,
    servico_id text NOT NULL,
    unit_no int NOT NULL,
    periodo tstzrange NOT NULL CHECK (NOT isempty(periodo)),
    pet text NOT NULL,
    cliente text NOT NULL,
    status text NOT NULL CHECK (status IN ('ativa', 'cancelada')),
    criada_em timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (loja_id, servico_id, unit_no) REFERENCES unidade (loja_id, servico_id, unit_no),
    EXCLUDE USING gist (loja_id WITH =, servico_id WITH =, unit_no WITH =, periodo WITH &&) WHERE (status = 'ativa')
);

-- Idempotency-Key: a chave guarda o hash do corpo e a reserva criada. Mesma chave + outro corpo = 409.
CREATE TABLE IF NOT EXISTS idempotencia (
    chave text PRIMARY KEY,
    corpo_sha256 text NOT NULL,
    reserva_id uuid NOT NULL REFERENCES reserva (id)
);

-- Eventos gravados na mesma transação da mudança (outbox).
CREATE TABLE IF NOT EXISTS evento (
    id uuid PRIMARY KEY,
    reserva_id uuid NOT NULL REFERENCES reserva (id),
    tipo text NOT NULL CHECK (tipo IN ('booking.confirmed.v1', 'booking.cancelled.v1', 'booking.rescheduled.v1')),
    payload jsonb NOT NULL,
    ocorrido_em timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX IF NOT EXISTS evento_um_confirmado ON evento (reserva_id) WHERE tipo = 'booking.confirmed.v1';
CREATE UNIQUE INDEX IF NOT EXISTS evento_um_cancelado ON evento (reserva_id) WHERE tipo = 'booking.cancelled.v1';
