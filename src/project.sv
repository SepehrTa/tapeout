  `default_nettype none

  module tt_um_sepehrta_hello (
      input  wire [7:0] ui_in,    // Dedicated inputs
      output wire [7:0] uo_out,   // Dedicated outputs
      input  wire [7:0] uio_in,   // IOs: Input path
      output wire [7:0] uio_out,  // IOs: Output path
      output wire [7:0] uio_oe,   // IOs: Enable path (0=input, 1=output)
      input  wire       ena,      // Always 1 when powered
      input  wire       clk,      // Clock
      input  wire       rst_n     // Active-low reset
  );

      // Tie off unused bidirectional outputs
      assign uio_out = 8'b0;
      assign uio_oe  = 8'b0;

      // Instantiate the parameterized counter
      counter #(
          .WIDTH(8)
      ) u_counter (
          .din   (ui_in),
          .ena   (uio_in[1]),
          .clk   (clk),
          .rst_n (rst_n),
          .load  (uio_in[0]),
          .dout  (uo_out)
      );

      // Prevent lint warnings for unused uio_in bits
      wire _unused = &{uio_in[7:1], ena, 1'b0};

  endmodule : tt_um_sepehrta_hello
