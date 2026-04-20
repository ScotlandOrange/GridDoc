/**
 * No-op Chinese stemmer for Sphinx search.
 * Chinese text is already tokenized by jieba during build;
 * browser-side stemming is unnecessary.
 */
var ChineseStemmer = function () {
  this.stemWord = function (w) { return w; };
};
