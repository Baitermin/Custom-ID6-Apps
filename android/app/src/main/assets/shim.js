// The Windows installer gives the page its window.goX functions (WebView2 Bind). This recreates them on Android:
// each call goes to the Go installer through the ID6Native object and comes back as a Promise.
(function () {
  ["goBootstrap", "goSetTheme", "goSetLanguage", "goClearRemembered", "goFindCar",
   "goConnect", "goDoAction", "goPullDiagnostics", "goQuit",
   "goCheckApps", "goAppVersions", "goUseAppVersion"].forEach(function (name) {
    window[name] = function () {
      var args = Array.prototype.slice.call(arguments);
      return new Promise(function (resolve, reject) {
        var answer = JSON.parse(ID6Native.call(name, JSON.stringify(args)));
        if ("error" in answer) reject(answer.error); else resolve(answer.result);
      });
    };
  });
})();
