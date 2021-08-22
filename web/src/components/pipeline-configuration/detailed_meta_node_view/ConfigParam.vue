<template>
    <v-container>
        <div>
           {{id}}
            <v-icon>
                mdi-power-on
            </v-icon>
            {{type}}
        </div>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import { mdiPowerOn } from '@mdi/js';
@Component({
    name: "config-param",
    components:  {},
})

export default class ConfigParam extends Vue {
    @Prop()
    private id!: string

    @Prop()
    private type!: string
}
</script>