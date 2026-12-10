-- SQLite schema for new WikiForum installations.
CREATE TABLE IF NOT EXISTS /*_*/wikiforum_category (
	wfc_category INTEGER PRIMARY KEY AUTOINCREMENT,
	wfc_category_name TEXT NOT NULL,
	wfc_sortkey INTEGER NOT NULL DEFAULT '9',
	wfc_added_timestamp TEXT NOT NULL DEFAULT '',
	wfc_added_actor INTEGER NULL DEFAULT NULL,
	wfc_added_user_ip TEXT NOT NULL DEFAULT '',
	wfc_edited_timestamp TEXT NULL default NULL,
	wfc_edited_actor INTEGER NULL DEFAULT NULL,
	wfc_edited_user_ip TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS /*_*/wikiforum_forums (
	wff_forum INTEGER PRIMARY KEY AUTOINCREMENT,
	wff_forum_name TEXT NOT NULL,
	wff_description TEXT NOT NULL,
	wff_category INTEGER NOT NULL,
	wff_sortkey INTEGER NOT NULL DEFAULT '9',
	wff_thread_count INTEGER NOT NULL DEFAULT 0,
	wff_reply_count INTEGER NOT NULL DEFAULT 0,
	wff_last_post_actor INTEGER NULL DEFAULT NULL,
	wff_last_post_user_ip TEXT NOT NULL DEFAULT '',
	wff_last_post_timestamp TEXT NOT NULL DEFAULT '',
	wff_added_timestamp TEXT NOT NULL DEFAULT '',
	wff_added_actor INTEGER NULL DEFAULT NULL,
	wff_added_user_ip TEXT NOT NULL DEFAULT '',
	wff_edited_timestamp TEXT NOT NULL DEFAULT '',
	wff_edited_actor INTEGER NULL DEFAULT NULL,
	wff_edited_user_ip TEXT NOT NULL DEFAULT '',
	wff_announcement INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS /*_*/wikiforum_threads (
	wft_thread INTEGER PRIMARY KEY AUTOINCREMENT,
	wft_thread_name TEXT NOT NULL,
	wft_text TEXT NOT NULL,
	wft_sticky INTEGER NOT NULL DEFAULT 0,
	wft_posted_timestamp TEXT NOT NULL DEFAULT '',
	wft_actor INTEGER NULL DEFAULT NULL,
	wft_user_ip TEXT NOT NULL DEFAULT '',
	wft_edit_timestamp TEXT NOT NULL DEFAULT '',
	wft_edit_actor INTEGER NULL DEFAULT NULL,
	wft_edit_user_ip TEXT NOT NULL DEFAULT '',
	wft_closed_timestamp TEXT NOT NULL DEFAULT '',
	wft_closed_actor INTEGER NULL DEFAULT NULL,
	wft_closed_user_ip TEXT NOT NULL DEFAULT '',
	wft_forum INTEGER NOT NULL DEFAULT 0,
	wft_reply_count INTEGER NOT NULL DEFAULT 0,
	wft_view_count INTEGER NOT NULL DEFAULT 0,
	wft_last_post_actor INTEGER NULL DEFAULT NULL,
	wft_last_post_user_ip TEXT NOT NULL DEFAULT '',
	wft_last_post_timestamp TEXT NOT NULL DEFAULT ''
);


CREATE TABLE IF NOT EXISTS /*_*/wikiforum_replies (
	wfr_reply_id INTEGER PRIMARY KEY AUTOINCREMENT,
	wfr_reply_text TEXT NOT NULL,
	wfr_posted_timestamp TEXT NOT NULL DEFAULT '',
	wfr_actor INTEGER NULL DEFAULT NULL,
	wfr_user_ip TEXT NOT NULL DEFAULT '',
	wfr_edit_timestamp TEXT NOT NULL DEFAULT '',
	wfr_edit_actor INTEGER NULL DEFAULT NULL,
	wfr_edit_user_ip TEXT NOT NULL DEFAULT '',
	wfr_thread INTEGER NOT NULL
);
