CREATE TABLE /*_*/wikiforum_activity (
 wfa_id VARCHAR(64) NOT NULL PRIMARY KEY,
 wfa_user BIGINT NOT NULL,
 wfa_topic BIGINT NOT NULL,
 wfa_reply BIGINT NOT NULL,
 wfa_time VARCHAR(14) NOT NULL,
 wfa_kind VARCHAR(16) NOT NULL,
 wfa_parent VARCHAR(64) NOT NULL,
 wfa_reason VARCHAR(250) NOT NULL,
 wfa_revision VARCHAR(32) NOT NULL
);
CREATE INDEX /*i*/wfa_inbox ON /*_*/wikiforum_activity (wfa_kind, wfa_user);
CREATE INDEX /*i*/wfa_history ON /*_*/wikiforum_activity (wfa_parent, wfa_time);
