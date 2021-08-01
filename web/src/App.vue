<template>
  <v-app>
    <v-app-bar
      app
      color="primary"
    >
      <div class="d-flex align-center">
        <v-img
          class="shrink mr-2"
          contain
          v-bind:src="require('./assets/' + logo)"
          transition="scale-transition"
          width="110"
        />
      </div>

      <v-spacer></v-spacer>
      
      <template v-slot:extension>
        <v-tabs centered color="blue">
          <v-tab>Application</v-tab>
          <v-tab>Documentation</v-tab>
          <v-tab>Other</v-tab>
          <v-tab-item> 
              <v-tabs centered color="blue">
                <v-tab>Build</v-tab>
                <v-tab>Configure</v-tab>
                <v-tab>Loading</v-tab>
                <v-tab>Plots</v-tab>
              </v-tabs>
          </v-tab-item>
        </v-tabs>
      </template>

      <v-btn icon v-on:click="changeThemeMode" :color="iconModeColor">
        <v-icon>{{iconModeMDI}}</v-icon>
      </v-btn>
    </v-app-bar>

    <v-main>
      <router-view/>
    </v-main>
  </v-app>
</template>

<script lang="ts">
  import { Component, Vue } from "vue-property-decorator";

  /**
   * Main component of the Web UI
   */
  @Component({
    name: "App"
  })
  export default class App extends Vue {
  
    /**
     * Getter for the BrainLib logo
     */
    get logo(): string {
      return this.$vuetify.theme.dark ? "BrainLibLogoDark.svg" : "BrainLibLogo.svg";
    }

    /**
     * Getter for the darkmode/lightmode button color
     */
    get iconModeColor(): string {
      return this.$vuetify.theme.dark ? "orange" : "blue";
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
