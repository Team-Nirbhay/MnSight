DO $mnsight$ BEGIN

IF to_regclass('public.mines') IS NOT NULL THEN RAISE EXCEPTION 'MnSight database already initialized; refusing to reseed'; END IF;

CREATE TYPE datasourceenum AS ENUM ('VERIFIED_INPUT','MODEL_DERIVED','SIMULATED');

CREATE TABLE mines (
	id VARCHAR NOT NULL, 
	name VARCHAR NOT NULL, 
	state VARCHAR, 
	latitude FLOAT, 
	longitude FLOAT, 
	geometry geometry(POINT,4326), 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now(), 
	PRIMARY KEY (id)
);

CREATE INDEX IF NOT EXISTS idx_mines_geometry ON mines USING gist (geometry);

CREATE INDEX IF NOT EXISTS ix_mines_id ON mines (id);

CREATE TABLE blasting_schedules (
	id SERIAL NOT NULL, 
	mine_id VARCHAR NOT NULL, 
	blast_id VARCHAR NOT NULL, 
	scheduled_time TIMESTAMP WITH TIME ZONE NOT NULL, 
	location VARCHAR NOT NULL, 
	estimated_yield FLOAT, 
	data_source datasourceenum NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(mine_id) REFERENCES mines (id)
);

CREATE INDEX IF NOT EXISTS ix_blasting_schedules_id ON blasting_schedules (id);

CREATE TABLE equipment (
	id SERIAL NOT NULL, 
	equipment_id VARCHAR NOT NULL, 
	mine_id VARCHAR NOT NULL, 
	equipment_type VARCHAR NOT NULL, 
	status VARCHAR NOT NULL, 
	available_hours FLOAT NOT NULL, 
	data_source datasourceenum NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now(), 
	PRIMARY KEY (id), 
	FOREIGN KEY(mine_id) REFERENCES mines (id)
);

CREATE UNIQUE INDEX IF NOT EXISTS ix_equipment_equipment_id ON equipment (equipment_id);

CREATE INDEX IF NOT EXISTS ix_equipment_id ON equipment (id);

CREATE TABLE mine_schedules (
	id SERIAL NOT NULL, 
	mine_id VARCHAR NOT NULL, 
	shift_id VARCHAR NOT NULL, 
	shift_date DATE NOT NULL, 
	start_time TIMESTAMP WITH TIME ZONE NOT NULL, 
	end_time TIMESTAMP WITH TIME ZONE NOT NULL, 
	assigned_workers INTEGER NOT NULL, 
	data_source datasourceenum NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(mine_id) REFERENCES mines (id)
);

CREATE INDEX IF NOT EXISTS ix_mine_schedules_id ON mine_schedules (id);

CREATE TABLE production_forecasts (
	id SERIAL NOT NULL, 
	mine_id VARCHAR NOT NULL, 
	forecast_date DATE NOT NULL, 
	predicted_tonnage FLOAT NOT NULL, 
	lower_bound_tonnage FLOAT, 
	upper_bound_tonnage FLOAT, 
	model_name VARCHAR, 
	model_version VARCHAR, 
	confidence FLOAT, 
	data_source datasourceenum NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now(), 
	PRIMARY KEY (id), 
	FOREIGN KEY(mine_id) REFERENCES mines (id)
);

CREATE INDEX IF NOT EXISTS ix_production_forecasts_id ON production_forecasts (id);

CREATE TABLE production_records (
	id SERIAL NOT NULL, 
	mine_id VARCHAR NOT NULL, 
	record_date DATE NOT NULL, 
	actual_tonnage FLOAT, 
	target_tonnage FLOAT NOT NULL, 
	data_source datasourceenum NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now(), 
	PRIMARY KEY (id), 
	FOREIGN KEY(mine_id) REFERENCES mines (id)
);

CREATE INDEX IF NOT EXISTS ix_production_records_id ON production_records (id);

CREATE TABLE risk_predictions (
	id SERIAL NOT NULL, 
	mine_id VARCHAR NOT NULL, 
	risk_level VARCHAR NOT NULL, 
	expected_shortfall FLOAT NOT NULL, 
	probability FLOAT NOT NULL, 
	model_name VARCHAR, 
	model_version VARCHAR, 
	data_source datasourceenum NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE DEFAULT now(), 
	PRIMARY KEY (id), 
	FOREIGN KEY(mine_id) REFERENCES mines (id)
);

CREATE INDEX IF NOT EXISTS ix_risk_predictions_id ON risk_predictions (id);

INSERT INTO mines (id,name,state,latitude,longitude,geometry) VALUES
('SIM-MINE-A','Simulated Alpha Mine','Simulated State',21.1458,79.0882,ST_SetSRID(ST_MakePoint(79.0882,21.1458),4326)),
('SIM-MINE-B','Simulated Beta Mine','Simulated State',21.2,79.1,ST_SetSRID(ST_MakePoint(79.1,21.2),4326));

INSERT INTO production_records (mine_id,record_date,actual_tonnage,target_tonnage,data_source) VALUES
('SIM-MINE-A',CURRENT_DATE,NULL,500,'SIMULATED'),
('SIM-MINE-B',CURRENT_DATE,NULL,300,'SIMULATED');

INSERT INTO equipment (equipment_id,mine_id,equipment_type,status,available_hours,data_source) VALUES
('EQ-SIM-1','SIM-MINE-A','Excavator','OPERATIONAL',12,'SIMULATED'),
('EQ-SIM-2','SIM-MINE-B','Dumper','IN_MAINTENANCE',0,'SIMULATED');

INSERT INTO mine_schedules (mine_id,shift_id,shift_date,start_time,end_time,assigned_workers,data_source) VALUES ('SIM-MINE-A','SHIFT-SIM-1',CURRENT_DATE,NOW(),NOW()+INTERVAL '8 hours',45,'SIMULATED');

INSERT INTO blasting_schedules (mine_id,blast_id,scheduled_time,location,estimated_yield,data_source) VALUES ('SIM-MINE-A','BLAST-SIM-1',NOW()+INTERVAL '24 hours','Sector 7G',150,'SIMULATED');

END $mnsight$;
