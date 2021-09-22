import Vue from 'vue';
import Vuetify from 'vuetify/lib/framework';

Vue.use(Vuetify);

export default new Vuetify({
    theme: {
        options: {
            customProperties: true
        },
        themes: {
            light: {
                primary: "#0692FD",
                accent: "#0692FD",
                contrast: "#555555"
            },
            dark: {
                primary: "#0692FD",
                accent: "#0692FD",
                contrast: "#999999",
            },
        },
    },
});
