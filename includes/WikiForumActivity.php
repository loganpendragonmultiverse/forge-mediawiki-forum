<?php

use MediaWiki\Html\Html;
use MediaWiki\MediaWikiServices;
use MediaWiki\SpecialPage\SpecialPage;
use MediaWiki\Registration\ExtensionRegistry;
use MediaWiki\User\User;

/** Keep watches and moderation decisions separate from the original posts. */
final class WikiForumActivity {
	private static function db() {
		return MediaWikiServices::getInstance()->getDBLoadBalancer()->getConnection( DB_PRIMARY );
	}

	private static function page( string $view ): string {
		return SpecialPage::getTitleFor( 'WikiForum' )->getLocalURL( [ 'activity' => $view ] );
	}

	private static function canSee( User $user, WFThread $thread ): bool {
		return $user->isRegistered() && !$user->getBlock() && $user->isAllowed( 'read' ) &&
			MediaWikiServices::getInstance()->getPermissionManager()->userCan( 'read', $user, SpecialPage::getTitleFor( 'WikiForum', $thread->getName() ) );
	}

	private static function watchId( User $user, int $thread ): string {
		return 'w-' . $user->getId() . '-' . $thread;
	}

	private static function control( User $user, string $action, int $thread, int $reply = 0,
		string $case = '', string $revision = ''
	): string {
		$fields = '';
		foreach ( [
			'wpToken' => $user->getEditToken(), 'operation' => $action, 'topic' => $thread,
			'item' => $reply, 'ticket' => $case, 'revision' => $revision
		] as $name => $value ) {
			$fields .= Html::hidden( $name, $value );
		}
		if ( in_array( $action, [ 'report', 'resolve', 'return' ], true ) ) {
			$fields .= Html::input( 'reason', '', 'text', [
				'placeholder' => wfMessage( 'wikiforum-activity-reason' )->text(),
				'aria-label' => wfMessage( 'wikiforum-activity-reason' )->text(),
				'required' => true, 'maxlength' => 250
			] );
		}
		return Html::rawElement( 'form', [
			'method' => 'post', 'action' => self::page( 'desk' ), 'class' => 'wf-activity-' . $action
		], $fields . Html::element( 'button', [ 'type' => 'submit' ],
			wfMessage( 'wikiforum-activity-' . $action )->text() ) );
	}

	public static function controls( User $user, WFThread $thread, int $reply = 0 ): string {
		if ( !self::canSee( $user, $thread ) ) {
			return '';
		}
		$id = (int)$thread->getId();
		if ( $reply ) {
			return self::control( $user, 'report', $id, $reply );
		}
		$db = self::db();
		$watch = $db->selectRow( 'wikiforum_activity', '*',
			[ 'wfa_id' => self::watchId( $user, $id ) ], __METHOD__ );
		return self::control( $user, $watch ? 'unwatch' : 'watch', $id ) .
			self::control( $user, 'report', $id );
	}

	private static function change( User $user, $request ): void {
		$db = self::db();
		$id = $request->getInt( 'topic' );
		$reply = $request->getInt( 'item' );
		$thread = WFThread::newFromID( $id );
		if ( !$thread || !self::canSee( $user, $thread ) ) {
			return;
		}
		$op = $request->getText( 'operation' );
		$key = self::watchId( $user, $id );
		$base = [
			'wfa_user' => $user->getId(), 'wfa_topic' => $id, 'wfa_reply' => 0,
			'wfa_time' => wfTimestampNow(), 'wfa_reason' => '', 'wfa_parent' => '',
			'wfa_revision' => bin2hex( random_bytes( 12 ) )
		];
		if ( $op === 'unwatch' ) {
			$db->delete( 'wikiforum_activity', [ 'wfa_id' => $key ], __METHOD__ );
			return;
		}
		if ( $op === 'watch' ) {
			$db->insert( 'wikiforum_activity', [ 'wfa_id' => $key, 'wfa_kind' => 'watch' ] + $base,
				__METHOD__, [ 'IGNORE' ] );
			return;
		}
		if ( $op === 'read' ) {
			$last = $db->selectField( 'wikiforum_replies', 'MAX(wfr_reply_id)', [ 'wfr_thread' => $id ], __METHOD__ );
			$db->update( 'wikiforum_activity', [ 'wfa_reply' => (int)$last ],
				[ 'wfa_id' => $key, $db->expr( 'wfa_reply', '<', (int)$last ) ], __METHOD__ );
			return;
		}
		$reason = trim( $request->getText( 'reason' ) );
		if ( $reason === '' || mb_strlen( $reason ) > 250 ) {
			return;
		}
		$base['wfa_reason'] = $reason;
		$base['wfa_id'] = bin2hex( random_bytes( 16 ) );
		if ( $op === 'report' ) {
			if ( $reply ) {
				$item = WFReply::newFromID( $reply );
				if ( !$item || !$item->belongsTo( $thread ) ) {
					return;
				}
			}
			$base['wfa_reply'] = $reply;
			$base['wfa_kind'] = 'open';
			$db->insert( 'wikiforum_activity', $base, __METHOD__ );
		} elseif ( $user->isAllowed( 'wikiforum-moderator' ) && in_array( $op, [ 'resolve', 'return' ], true ) ) {
			$ticket = $request->getText( 'ticket' );
			$db->startAtomic( __METHOD__ );
			$db->update( 'wikiforum_activity',
				[ 'wfa_kind' => $op === 'resolve' ? 'closed' : 'open', 'wfa_revision' => $base['wfa_revision'] ],
				[ 'wfa_id' => $ticket, 'wfa_topic' => $id, 'wfa_kind' => $op === 'resolve' ? 'open' : 'closed',
					'wfa_revision' => $request->getText( 'revision' ) ], __METHOD__ );
			if ( $db->affectedRows() ) {
				$base['wfa_kind'] = $op;
				$base['wfa_parent'] = $ticket;
				$db->insert( 'wikiforum_activity', $base, __METHOD__ );
			}
			$db->endAtomic( __METHOD__ );
		}
	}

	public static function render( $page, bool $readOnly ): bool {
		$user = $page->getUser();
		$request = $page->getRequest();
		$out = $page->getOutput();
		$view = $request->getText( 'activity' );
		if ( !$user->isRegistered() || !$user->isAllowed( 'read' ) ) {
			return false;
		}
		$out->addHTML( Html::element( 'a', [ 'href' => self::page( 'desk' ), 'class' => 'wf-desk' ],
			wfMessage( 'wikiforum-activity-desk' )->text() ) );
		if ( $view !== 'desk' ) {
			return false;
		}
		if ( $request->wasPosted() ) {
			if ( $readOnly || !$user->matchEditToken( $request->getVal( 'wpToken' ) ) ) {
				$out->addWikiMsg( $readOnly ? 'wikiforum-error-readonly' : 'sessionfailure' );
				return true;
			}
			self::change( $user, $request );
			$out->redirect( self::page( 'desk' ) );
			return true;
		}
		$db = self::db();
		$out->addHTML( Html::element( 'h2', [], wfMessage( 'wikiforum-activity-digest' )->text() ) );
		foreach ( $db->select( 'wikiforum_activity', '*',
			[ 'wfa_kind' => 'watch', 'wfa_user' => $user->getId() ], __METHOD__ ) as $watch ) {
			$topic = WFThread::newFromID( $watch->wfa_topic );
			if ( !$topic || !self::canSee( $user, $topic ) ) {
				continue;
			}
			$counts = $db->selectRow( 'wikiforum_replies', [ 'total' => 'COUNT(*)', 'first_id' => 'MIN(wfr_reply_id)' ],
				[ 'wfr_thread' => $watch->wfa_topic, $db->expr( 'wfr_reply_id', '>', (int)$watch->wfa_reply ) ], __METHOD__ );
			$out->addHTML( Html::rawElement( 'section', [ 'class' => 'wf-watch' ],
				$topic->showLink( (int)$counts->first_id ) . ' ' .
				wfMessage( 'wikiforum-activity-unread', $counts->total )->escaped() .
				self::control( $user, 'read', $watch->wfa_topic ) .
				self::control( $user, 'unwatch', $watch->wfa_topic ) ) );
		}
		if ( $user->isAllowed( 'wikiforum-moderator' ) ) {
			$out->addHTML( Html::element( 'h2', [], wfMessage( 'wikiforum-activity-queue' )->text() ) );
			$offset = max( 0, $request->getInt( 'offset' ) );
			$tickets = $db->select( 'wikiforum_activity', '*', [ 'wfa_kind' => [ 'open', 'closed' ] ], __METHOD__,
				[ 'ORDER BY' => 'wfa_time DESC, wfa_id DESC', 'LIMIT' => 51, 'OFFSET' => $offset ] );
			$i = 0;
			foreach ( $tickets as $ticket ) {
				if ( ++$i > 50 ) {
					break;
				}
				$topic = WFThread::newFromID( $ticket->wfa_topic );
				if ( !$topic || !self::canSee( $user, $topic ) ) {
					continue;
				}
				$reply = $ticket->wfa_reply ? WFReply::newFromID( $ticket->wfa_reply ) : false;
				if ( $ticket->wfa_reply && ( !$reply || !$reply->belongsTo( $topic ) ) ) {
					continue;
				}
				$html = $topic->showLink( (int)$ticket->wfa_reply ) .
					Html::element( 'blockquote', [], mb_substr( ( $reply ?: $topic )->getText(), 0, 300 ) ) .
					Html::element( 'p', [], $ticket->wfa_reason );
				foreach ( $db->select( 'wikiforum_activity', '*', [ 'wfa_parent' => $ticket->wfa_id ],
					__METHOD__, [ 'ORDER BY' => 'wfa_time ASC, wfa_id ASC' ] ) as $log ) {
					$html .= Html::element( 'p', [], $log->wfa_time . ' · #' . $log->wfa_user . ' · ' .
						wfMessage( 'wikiforum-activity-' . $log->wfa_kind )->text() . ' · ' . $log->wfa_reason );
				}
				$html .= self::control( $user, $ticket->wfa_kind === 'open' ? 'resolve' : 'return',
					$ticket->wfa_topic, 0, $ticket->wfa_id, $ticket->wfa_revision );
				$out->addHTML( Html::rawElement( 'section', [ 'class' => 'wf-ticket' ], $html ) );
			}
			foreach ( [ -50, 50 ] as $step ) {
				if ( ( $step < 0 && $offset > 0 ) || ( $step > 0 && $i > 50 ) ) {
					$out->addHTML( Html::element( 'a', [ 'href' => SpecialPage::getTitleFor( 'WikiForum' )->getLocalURL(
						[ 'activity' => 'desk', 'offset' => max( 0, $offset + $step ) ] ) ],
						wfMessage( $step < 0 ? 'previouspage' : 'nextpage' )->text() ) );
				}
			}
		}
		if ( $user->isAllowed( 'wikiforum-admin' ) ) {
			$out->addHTML( Html::element( 'h2', [], wfMessage( 'wikiforum-activity-check' )->text() ) );
			$report = [ 'MediaWiki' => MW_VERSION, 'WikiForum' => ExtensionRegistry::getInstance()->isLoaded( 'WikiForum' ),
				'Echo' => ExtensionRegistry::getInstance()->isLoaded( 'Echo' ), 'readOnly' => $readOnly,
				'moderator' => $user->isAllowed( 'wikiforum-moderator' ) ];
			foreach ( [ 'category', 'forums', 'threads', 'replies', 'activity' ] as $table ) {
				$report[$table] = $db->tableExists( 'wikiforum_' . $table, __METHOD__ );
			}
			$report['replyActor'] = $db->fieldExists( 'wikiforum_replies', 'wfr_actor', __METHOD__ );
			$item = $db->selectRow( 'wikiforum_replies', [ 'wfr_reply_id', 'wfr_thread' ], [], __METHOD__,
				[ 'ORDER BY' => 'wfr_reply_id DESC' ] );
			$out->addHTML( Html::element( 'pre', [ 'class' => 'wf-readiness' ], json_encode( $report, JSON_PRETTY_PRINT ) ) );
			if ( $item ) {
				$topic = WFThread::newFromID( $item->wfr_thread );
				if ( $topic && self::canSee( $user, $topic ) ) {
					$out->addHTML( $topic->showLink( (int)$item->wfr_reply_id ) );
				}
			}
		}
		return true;
	}
}
