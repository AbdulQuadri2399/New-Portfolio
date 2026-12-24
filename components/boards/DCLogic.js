import React from "react";

// The canvas boards were written against a small runtime whose component API
// matches React's class components, so the base class is just React.Component.
export class DCLogic extends React.Component {}

const KEY = "aq-theme";

// Dark is the default (pages pass startDark). A visitor's own choice is saved and
// carried across pages: read after mount, written whenever `dark` changes.
export function withSavedTheme(Logic) {
  const mount = Logic.prototype.componentDidMount;
  const update = Logic.prototype.componentDidUpdate;
  Logic.prototype.componentDidMount = function componentDidMount() {
    if (mount) mount.call(this);
    let saved = null;
    try { saved = window.localStorage.getItem(KEY); } catch (e) {}
    if (saved === "dark" || saved === "light") {
      const dark = saved === "dark";
      if (dark !== this.state.dark) this.setState({ dark });
    }
  };
  Logic.prototype.componentDidUpdate = function componentDidUpdate(prevProps, prevState) {
    if (update) update.call(this, prevProps, prevState);
    if (prevState && prevState.dark !== this.state.dark) {
      try { window.localStorage.setItem(KEY, this.state.dark ? "dark" : "light"); } catch (e) {}
      document.documentElement.style.background = this.state.dark ? "#121211" : "#f6efd6";
      if (this.canvas && this.drawThreads) requestAnimationFrame(() => this.drawThreads(true));
    }
  };
  return Logic;
}
