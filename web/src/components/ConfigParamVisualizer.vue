<template>
    <v-container :id=id>
        <v-card :style="styles"
        elevation="0">
            {{id}}
            <v-icon>
                mdi-power-on
            </v-icon>
            {{type}}
        </v-card>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import { mdiPowerOn } from '@mdi/js';
@Component({
    name: "config-param-visualizer",
    components:  {},
})


export default class ConfigParamVisualizer extends Vue {
    @Prop()
    private id!: string;

    @Prop()
    private type!: string;

    @Prop()
    private offset!: number;

    get styles()  {
        const s: any = {};
        var container_width = 0
        var w = document.getElementById(this.id)?.clientWidth;
        if (w != undefined){
            container_width += w;
        }
        let offsett = this.offset - container_width / 2;
        s.left = offsett + "px";
        return s;
    }

}
</script>
