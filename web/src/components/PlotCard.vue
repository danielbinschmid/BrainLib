<template>
    <div>
        <v-expand-transition>
            <v-card
                :ripple="false"
                class="pa-md-4 mx-auto"
                v-if="isVisible"
                @click.stop="$emit('update:minimized', !plot.minimized)"
            >
                <v-card-title>
                    <v-tooltip top>
                        <template v-slot:activator="{ on, attrs }">
                            <span
                                class="card-title-flex-box"
                                v-bind="attrs"
                                v-on="on"
                                >{{ plot.name }}</span
                            >
                        </template>
                        <span>{{ plot.name }}</span>
                    </v-tooltip>
                    <v-btn icon color="accent">
                        <v-icon v-show="!plot.minimized"
                            >mdi-window-minimize</v-icon
                        >
                        <v-icon v-show="plot.minimized"
                            >mdi-window-maximize</v-icon
                        >
                    </v-btn>
                </v-card-title>
                <v-expand-transition>
                    <div
                        v-show="!plot.minimized"
                        @click.stop="$emit('selectPlot', plot)"
                    >
                        <div class="plot-no-events">
                            <plot-renderer :plot="plot" :dataFrame="dataFrame"/>
                        </div>
                    </div>
                </v-expand-transition>
            </v-card>
        </v-expand-transition>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Prop } from "vue-property-decorator";
import Component from "vue-class-component";
import PlotRenderer from "../components/PlotRenderer.vue";
import { IPlot } from "../data/Plot";
import * as api from "../data/api";

/**
 * Component of the plot cards for the Web UI.
 */
@Component({
    name: "PlotCard",
    components: {
        PlotRenderer,
    },
})
export default class PlotCard extends Vue {
    /**
     * Defines the visibility of the card.
     */
    @Prop({ type: Boolean })
    isVisible!: boolean;

    /**
     * The plot, which should be rendered in the card.
     */
    @Prop({ type: Object })
    plot!: IPlot;
    
    /**
     * 
     */
    @Prop()
    dataFrame!: api.DataFrame;
}
</script>
<style>
.plot-no-events {
    cursor: not-allowed;
    pointer-events: none;
}
.card-title-flex-box {
    flex: 1 0 0px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
</style>