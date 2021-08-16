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
                primary: "#FAFAFA",
                accent: "#0692FD",
                contrast: "#555555"
            },
            dark: {
                primary: "#424242",
                accent: "#0692FD",
                contrast: "#999999"
            },
        },
    },
});
