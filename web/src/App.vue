<template>
  <v-app>
    <v-app-bar app color="primary" height="64px">
      <div class="brainlib-logo" v-ripple>
        <img
          :src="require('./assets/' + logo)"
          style="height: 100%"
          @click="$router.push('/')"
        />
      </div>
      <v-tabs
        centered
        color="accent"
        style="flex: 1 1 10px; min-width: 0"
        show-arrows
      >
        <v-tab to="/">Build</v-tab>
        <v-tab to="/configure">Configure</v-tab>
        <v-tab to="/loading">Loading</v-tab>
        <v-tab to="/plots">Plots</v-tab>
      </v-tabs>

      <v-btn icon color="accent">
        <v-icon>mdi-file-document-outline</v-icon>
      </v-btn>
      <v-btn icon @click="changeThemeMode" :color="iconModeColor">
        <v-icon>{{ iconModeMDI }}</v-icon>
      </v-btn>
    </v-app-bar>

    <v-main>
      <router-view />
    </v-main>
  </v-app>
</template>

<script lang="ts">
import { Component, Vue } from "vue-property-decorator";
/**
 * Main component of the Web UI
 */
@Component({
  name: "App",
})
export default class App extends Vue {
  /**
   * Getter for the BrainLib logo
   */
  get logo(): string {
    return this.$vuetify.theme.dark
      ? "BrainLibLogoDark.svg"
      : "BrainLibLogo.svg";
  }
  /**
   * Getter for the darkmode/lightmode button color
   */
  get iconModeColor(): string {
    return this.$vuetify.theme.dark ? "orange" : "accent";
  }
  /**
   * Getter for the icon of the darkmode/lightmode toggle button
   */
  get iconModeMDI(): string {
    return this.$vuetify.theme.dark ? "mdi-weather-sunny" : "mdi-weather-night";
  }
  /**
   * Called to change the theme from darkmode to lightmode and vice versa
   */
  changeThemeMode(): void {
    this.$vuetify.theme.dark = !this.$vuetify.theme.dark;
  }
}
</script>
<style>
.brainlib-logo {
  margin-top: -4px;
  margin-bottom: -4px;
  padding: 4px;
  height: inherit;
  cursor: pointer;
}
</style>