const wikimedia = require( 'eslint-config-wikimedia/flat' );
const legacy = require( './.eslintrc.json' );

module.exports = [
	...wikimedia( 'client', 'jquery', 'mediawiki' ),
	{ rules: legacy.rules },
	{ files: [ 'Gruntfile.js' ], languageOptions: { sourceType: 'commonjs' } }
];
