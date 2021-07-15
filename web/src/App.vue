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

  @Component({
    name: "App"
  })
  export default class App extends Vue {

    get logo(): string {
      return this.$vuetify.theme.dark ? "BrainLibLogoDark.svg" : "BrainLibLogo.svg";
    }
    get iconModeColor(): string {
      return this.$vuetify.theme.dark ? "orange" : "blue";
    }
    get iconModeMDI(): string {
      return this.$vuetify.theme.dark ? "mdi-weather-sunny" : "mdi-weather-night";
    }

    changeThemeMode(): void {
      this.$vuetify.theme.dark = !this.$vuetify.theme.dark;
    }
  }
</script>
