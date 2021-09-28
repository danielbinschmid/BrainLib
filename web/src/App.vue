<template>
    <v-app>
        <notification-snackbars/>
        <v-app-bar app height="64px">
            <div class="brainlib-logo" v-ripple>
                <v-tooltip bottom>
                    <template v-slot:activator="{ on, attrs }">
                        <img
                            :src="require('./assets/' + logo)"
                            style="height: 100%"
                            v-bind="attrs"
                            v-on="on"
                            @click="gotoRoot()"
                        />
                    </template>
                    <span>Home</span>
                </v-tooltip>
            </div>
            <v-tabs
                centered
                style="flex: 1 1 10px; min-width: 0"
                show-arrows
            >
                <v-tab to="/pipelines">Pipelines</v-tab>
                <v-tab to="/executions">Executions</v-tab>
                <v-tab to="/plots">Plots</v-tab>
            </v-tabs>

            <v-tooltip bottom>
                <template v-slot:activator="{ on, attrs }">
                    <v-btn icon color="accent" v-bind="attrs" v-on="on">
                        <v-icon>mdi-file-document-outline</v-icon>
                    </v-btn>
                </template>
                <span>Documentation</span>
            </v-tooltip>
            <v-tooltip bottom>
                <template v-slot:activator="{ on, attrs }">
                    <v-btn
                        icon
                        @click="changeThemeMode"
                        :color="iconModeColor"
                        v-bind="attrs"
                        v-on="on"
                    >
                        <v-icon>{{ iconModeMDI }}</v-icon>
                    </v-btn>
                </template>
                <span>{{ themeMode }}</span>
            </v-tooltip>
        </v-app-bar>

        <v-main>
            <router-view />
        </v-main>
    </v-app>
</template>

<script lang="ts">
import { Component, Vue } from "vue-property-decorator";
import NotificationSnackbars from "./components/NotificationSnackbars.vue";

/**
 * Main component of the Web UI
 */
@Component({
    name: "App",
    components: {
        NotificationSnackbars
    }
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
        return this.$vuetify.theme.dark
            ? "mdi-weather-sunny"
            : "mdi-weather-night";
    }

    get themeMode(): string {
        return this.$vuetify.theme.dark ? "Light Mode" : "Dark Mode";
    }

    /**
     * Called to change the theme from darkmode to lightmode and vice versa
     */
    private changeThemeMode(): void {
        this.$vuetify.theme.dark = !this.$vuetify.theme.dark;
    }

    /**
     * Goes to /
     */
    private gotoRoot(): void {
        if (this.$route.path != "/pipelines") {
            this.$router.push('/');
        }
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
    min-width: 115px; /* Workaround so that the highlight of the v-tabs is at the correct place */
}

html {
    overflow-x: hidden !important;
    overflow-y: auto !important;
}
</style>