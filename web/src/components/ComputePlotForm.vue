<template>
    <div>
        <v-form>
            <v-container fluid>
                <v-card class="pa-md-4 mx-auto">
                    <v-row>
                        <v-col cols="12" md="4">
                            <v-autocomplete
                                :items="plotTypes"
                                dense
                                filled
                                color="accent"
                                item-color="accent"
                                label="Type of Plot"
                            >
                            </v-autocomplete>

                            <v-autocomplete
                                :items="xAxisMetrics"
                                dense
                                filled
                                color="accent"
                                item-color="accent"
                                label="x-Axis Metric"
                            >
                            </v-autocomplete>

                            <v-autocomplete
                                :items="yAxisMetrics"
                                dense
                                filled
                                color="accent"
                                item-color="accent"
                                label="y-Axis Metric"
                            >
                            </v-autocomplete>
                        </v-col>
                    </v-row>
                    <v-row>
                        <v-col>
                            <v-btn color="accent" @click="compute"
                                >Compute</v-btn
                            >
                        </v-col>
                    </v-row>
                </v-card>
            </v-container>
        </v-form>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Prop } from "vue-property-decorator";
import Component from "vue-class-component";
/**
 * Main component of the plots' form for the users input in Web UI.
 */
@Component({
    name: "ComputePlotForm",
})
export default class ComputePlotForm extends Vue {
    /**
     * At the moment, the compute button adds a new example plot.
     * (Compute a new plot, depending on the users input.)
     */
    @Prop({ type: Function })
    compute!: void;

    /**
     * Getter for the available types of plots.
     */
    get plotTypes(): string[] {
        return ["Line Chart", "Bar-Chart", "Scatter", "Pie"];
    }
    /**
     * Getter for the available data for the x-axis.
     */
    get xAxisMetrics(): string[] {
        return ["Dimension", "Training Size", "n"];
    }
    /**
     * Getter for the available data for the y-axis.
     */
    get yAxisMetrics(): string[] {
        return ["Accuracy", "Similarity", "Probability (%)"];
    }
}
</script>