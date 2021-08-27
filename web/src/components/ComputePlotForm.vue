<template>
    <div>
        <v-form>
            <v-container fluid>
                <v-card class="pa-md-4 mx-auto">
                    <v-row v-for="(input, index) in inputs" :key="index">
                        <v-col
                            class="shrink"
                            xl="3"
                            lg="4"
                            md="6"
                            sm="12"
                            xs="12"
                        >
                            <v-autocomplete
                                v-if="input.type == 'autocomplete'"
                                :items="input.items"
                                dense
                                filled
                                :label="input.label"
                            ></v-autocomplete>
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
import { IFormInput } from "../data/FormInput";
import { FormType } from "../components/FormType";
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

    private formInputs: IFormInput[] = [];

    /**
     * Getter for the available form inputs and controls.
     */
    get inputs(): IFormInput[] {
        return this.formInputs;
    }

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

    /**
     * Vue: Run code after an instance is created.
     * (Loading the example data into the array before rendering the page.)
     */
    created(): void {
        this.inputs.push({
            type: FormType.AUTOCOMPLETE,
            label: "Type of Plot",
            items: ["Line Chart", "Bar-Chart", "Scatter", "Pie"],
        });
        this.inputs.push({
            type: FormType.AUTOCOMPLETE,
            label: "x-Axis Metric",
            items: ["Dimension", "Training Size", "n"],
        });
        this.inputs.push({
            type: FormType.AUTOCOMPLETE,
            label: "y-Axis Metric",
            items: ["Accuracy", "Similarity", "Probability (%)"],
        });
    }
}
</script>